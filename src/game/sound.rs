//! Per-frame audio mixing for the player's mode and surroundings.
//!
//! Part of `impl Game`, split out of main.rs; the struct and the frame loop stay there.
use super::super::*;

impl Game {
    /// Tell the sound what the aircraft and the camera are doing.
    pub(crate) fn update_audio(&mut self, cam: DVec3, fire: f32, in_menu: bool, c: &Controls, dt: f64, scrape: f32) {
        self.warn = if dt > 0.0 { self.warnings() } else { audio::Warn::default() };
        let (aircraft_live, master) = audio_levels(self.mode, self.crashed, in_menu, dt, self.sound_on, self.volume);
        let live = aircraft_live > 0.5;
        if live {
            self.warn.seeker = self.weapons.seeker_tone;
            self.warn.ap_off = self.real - self.ap_off_t < 1.5;
        }
        let p = &self.plane;
        let up = p.pos.normalize();
        let vs = p.vel.dot(up);
        let air = p.airspeed().length();
        // Jolts: quick changes in load stand out from a slow-following copy.
        let dg = p.g_load - self.g_slow;
        self.g_slow += dg * (dt * 8.0).min(1.0);
        let jolt = if live && !p.on_ground { dg.abs() } else { 0.0 };
        let mut events = Vec::new();
        if live {
            if jolt > 0.35 && self.real - self.last_bump > 0.15 {
                self.last_bump = self.real;
                events.push(audio::Event::Bump(((jolt - 0.2) * 1.5) as f32));
            }
            if p.on_ground && !self.was_ground {
                events.push(audio::Event::Touch((-self.prev_vs).max(0.5) as f32));
            }
            if (p.gear - self.prev_gear).abs() < 0.1 {
                if p.gear >= 1.0 && self.prev_gear < 1.0 {
                    events.push(audio::Event::Clunk(1.0));
                } else if p.gear <= 0.0 && self.prev_gear > 0.0 {
                    events.push(audio::Event::Clunk(0.8));
                } else if (self.prev_gear >= 1.0 || self.prev_gear <= 0.0) && p.gear > 0.0 && p.gear < 1.0 {
                    events.push(audio::Event::Clunk(0.4));
                }
            }
        }
        let gear_moving = live && p.gear > 0.0 && p.gear < 1.0 && p.gear != self.prev_gear;
        let flaps_moving = live && p.flaps != self.prev_flaps;
        (self.was_ground, self.prev_vs, self.prev_gear, self.prev_flaps) = (p.on_ground, vs, p.gear, p.flaps);
        let sa = p.stall_alpha();
        let ground_speed = (p.vel - up * vs).length();
        // The sound was tuned on the light single: a jet's airflow is scaled to match.
        let jet = !matches!(p.spec.sound, aircraft::Sound::Piston | aircraft::Sound::Rocket);
        let sk = if jet { 0.45 } else { 1.0 };
        let params = audio::Params {
            live: if live { 1.0 } else { 0.0 },
            master,
            rpm: (p.prop_rate * 60.0 / std::f64::consts::TAU) as f32,
            power: p.power as f32,
            throttle: p.throttle as f32,
            health: p.dmg.engine,
            prop: p.dmg.prop,
            airspeed: (if jet { p.ias() } else { air } * sk) as f32,
            vne: (p.spec.vne * sk) as f32,
            jet: if jet { 1.0 } else { 0.0 },
            n1: p.n1 as f32,
            fighter: match p.spec.sound { aircraft::Sound::Fighter => 1.0, aircraft::Sound::Turbojet => 2.0, _ => 0.0 },
            burner: p.burner as f32,
            four: if matches!(&p.spec.engine, aircraft::Engine::Fan(f) if f.n >= 4) { 1.0 } else { 0.0 },
            rocket: if matches!(p.spec.sound, aircraft::Sound::Rocket) { p.n1 as f32 } else { 0.0 },
            air: (plane::density(geo::pos_to_lla(p.pos).2) / plane::RHO0) as f32,
            g_load: p.g_load as f32,
            rough: p.air.sigma_w as f32,
            jolt: jolt as f32,
            buffet: if p.on_ground { 0.0 } else { (smoothstep(sa - 0.07, sa + 0.03, p.alpha.abs()) * smoothstep(10.0, 35.0, air)) as f32 },
            flutter: p.dmg.flutter,
            gear: p.gear as f32,
            gear_moving: if gear_moving { 1.0 } else { 0.0 },
            flaps: p.flaps as f32,
            flaps_moving: if flaps_moving { 1.0 } else { 0.0 },
            rolling: if p.on_ground { ground_speed as f32 } else { 0.0 },
            braking: if c.brake && p.on_ground { 1.0 } else { 0.0 },
            scrape,
            foliage: p.brushes.min(1.0) as f32,
            cracked: if p.dmg.crack[2] > 0.0 { 1.0 } else { 0.0 },
            cabin: if self.mode == Mode::Fly && self.cam_mode == 1 && !self.crashed && !in_menu { 1.0 } else { 0.0 },
            dist: (cam - p.pos).length() as f32,
            fire,
            rain: if in_menu { 0.0 } else { self.cam_rain },
            hail: if in_menu { 0.0 } else { self.cam_hail },
            warn: self.warn,
        };
        if let Some(a) = &self.audio {
            for e in events {
                a.event(e);
            }
            a.set(params);
            // The ground mix: the player's car and the nearest traffic, panned
            // around the camera. Silent in flight and in the menus.
            let ground_live = !self.crashed && !in_menu && dt > 0.0 && (self.mode.ground() || self.mode == Mode::Fall);
            let car = if ground_live {
                self.vehicle.as_ref().or_else(|| self.last_car.as_ref().filter(|v| v.speed().abs() > 0.3)).map(|v| audio::CarAudio {
                    pos: v.pos,
                    speed: v.speed() as f32,
                    rpm: v.rpm as f32,
                    load: v.load,
                    braking: v.brake,
                    handbrake: v.handbrake,
                    health: v.damage.health / vehicle::MAX_HEALTH,
                    surface: self.world.surface_at(v.pos).map_or(surface::Surface::Asphalt, |s| s.kind),
                })
            } else {
                None
            };
            let mut traffic = Vec::new();
            if ground_live {
                let focus = car.as_ref().map_or(self.character.pos, |c| c.pos);
                let mut bodies = Vec::new();
                self.world.traffic_bodies_near(focus, 140.0, &mut bodies);
                for b in &bodies {
                    let speed = b.velocity.length() as f32;
                    if b.kind == world::TrafficKind::Moving && speed > 0.4 {
                        traffic.push(audio::Emitter { pos: b.pos, kind: audio::EmitterKind::Traffic, speed, load: (speed / 22.0).min(1.0) });
                    }
                }
            }
            let mut sirens = Vec::new();
            if ground_live {
                self.law_audio(&mut sirens, &mut traffic);
            }
            let fall_wind = self.character.fall.is_some().then(|| self.character.vel.length() as f32).unwrap_or(0.0);
            a.set_world(audio::WorldAudio { cam, right: self.audio_right(cam), car, traffic, live: if ground_live { 1.0 } else { 0.0 }, wind: fall_wind, crowd: if ground_live { self.world.crowd_level } else { 0.0 }, sirens });
        }
    }
}
