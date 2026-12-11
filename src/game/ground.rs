//! Ground play each frame: walking, driving, the driverless car, falling, bailing out of cars and aircraft, interacting, crowd and weapon events.
//!
//! Part of `impl Game`, split out of main.rs; the struct and the frame loop stay there.
use super::super::*;

impl Game {
    pub(crate) fn handle_crowd_events(&mut self, events: &[world::CrowdEvent]) {
        use world::CrowdEventKind;
        let right = self.audio_right(self.cam_pos);
        let mut sounded = 0u8;
        for e in events {
            match e.kind {
                CrowdEventKind::Footstep => {
                    if sounded < 10 {
                        sounded += 1;
                        if let Some(a) = &self.audio {
                            let (gain, pan) = audio::emitter_gain_pan(self.cam_pos, right, e.pos);
                            a.event(audio::Event::Footstep { surface: surface::Surface::Concrete, gain, pan });
                        }
                    }
                }
                CrowdEventKind::Voice(kind) => {
                    if sounded < 10 {
                        sounded += 1;
                        if let Some(a) = &self.audio {
                            let (gain, pan) = audio::emitter_gain_pan(self.cam_pos, right, e.pos);
                            let kind = match kind {
                                pedestrians::Voice::Chatter => audio::VoiceKind::Chatter,
                                pedestrians::Voice::Scream => audio::VoiceKind::Scream,
                                pedestrians::Voice::Call => audio::VoiceKind::Call,
                            };
                            a.event(audio::Event::Voice { kind, gain, pan });
                        }
                    }
                }
                CrowdEventKind::Impact { by_player, damage, .. } => {
                    if by_player {
                        self.crime(wanted::Crime::Assault, e.pos);
                        if self.mode == Mode::Drive {
                            let side = self.vehicle.as_ref().map_or(0.0, |v| v.yaw.sin() as f32);
                            if let Some(v) = self.vehicle.as_mut() {
                                v.damage.hurt((damage * 0.012).clamp(0.4, 5.0), side);
                            }
                        }
                        self.status = t!("ground.crowd_hit").into();
                        self.status_until = self.real + 1.5;
                    }
                }
                CrowdEventKind::Died { by_player, cause, .. } => {
                    if by_player {
                        self.crime(wanted::Crime::Murder, e.pos);
                        self.status = t!("ground.crowd_witnessed").into();
                        self.status_until = self.real + 3.0;
                        self.flash.push((t!("ground.crowd_witnessed").to_string(), self.real));
                        if self.mode == Mode::Drive {
                            if let Some(v) = self.vehicle.as_mut() {
                                v.damage.hurt(2.0, 0.0);
                            }
                        }
                    }
                    let _ = cause;
                    if let Some(a) = &self.audio {
                        let (gain, pan) = audio::emitter_gain_pan(self.cam_pos, right, e.pos);
                        a.event(audio::Event::Voice { kind: audio::VoiceKind::Scream, gain, pan });
                    }
                }
                CrowdEventKind::Witness { by_player: true, .. } => {
                    self.crime(wanted::Crime::Witness, e.pos);
                }
                CrowdEventKind::Witness { by_player: false, .. } => {}
            }
        }
    }

    /// Interact with what is close: get into or out of a car, or an aircraft
    /// at an airport.
    pub(crate) fn interact(&mut self) {
        match self.mode {
            Mode::Drive => self.leave_car(),
            Mode::Fly if self.plane.on_ground => self.exit_aircraft(),
            Mode::Fly => self.bail_out(),
            Mode::Fall => {}
            Mode::Walk => {
                // Rolling out of a moving car is not the moment to grab a
                // door handle.
                if self.character.car_bailout.is_some() {
                    return;
                }
                // Nor is treading water: swim ashore first.
                if self.character.swimming {
                    self.status = t!("ground.swimming").into();
                    self.status_until = self.real + 2.0;
                    return;
                }
                // The car left behind first, then a police car, then a moving
                // car being flagged down, then a parked one at the kerb, then
                // an aircraft.
                if let Some(v) = self.last_car.as_ref().filter(|v| (v.pos - self.character.pos).length() < 4.0) {
                    let v = v.clone();
                    return self.enter_car(v);
                }
                if self.steal_police_car() {
                    return;
                }
                if let Some(car) = self.world.take_traffic_car(self.character.pos, TALK_RADIUS) {
                    let model = car.model.min(cars::N_MODELS as u8 - 1);
                    let mut v = vehicle::Vehicle::spawn(model, car.colour, car.pos, car.yaw);
                    // The car keeps the speed it was doing: a rolling start.
                    v.vel = car.velocity;
                    return self.enter_car(v);
                }
                if let Some(car) = self.world.take_parked_car(self.character.pos, TALK_RADIUS) {
                    let model = car.model.min(cars::N_MODELS as u8 - 1);
                    return self.enter_car(vehicle::Vehicle::spawn(model, car.colour, car.pos, car.yaw));
                }
                if self.enter_aircraft() {
                    return;
                }
                if !self.traffic_in_reach(TALK_RADIUS) {
                    self.status = t!("ground.nothing_to_interact_with").into();
                } else {
                    // Seen, but its tile is still loading: refuse rather than lose it.
                    self.status = t!("ground.car_not_ready").into();
                }
                self.status_until = self.real + 2.0;
            }
            _ => {}
        }
    }

    /// Leave a moving car: the body keeps the car's momentum, pushes off to
    /// the clear side and lands into the car-bailout roll; the car keeps
    /// rolling with nobody aboard.
    pub(crate) fn car_bailout(&mut self) {
        if self.mode != Mode::Drive {
            return;
        }
        let Some(mut v) = self.vehicle.take() else {
            self.mode = Mode::Walk;
            return;
        };
        if v.vel.length() < character::CAR_BAILOUT_SPEED {
            // A crawling stop: use the normal step out.
            self.vehicle = Some(v);
            self.exit_car();
            return;
        }
        let spot = vehicle::exit_spot(&v, &self.world);
        let up = v.up();
        let right = v.right();
        let side = if (spot - v.pos).dot(right) < 0.0 { -1.0 } else { 1.0 };
        let (east, north, _) = geo::enu(v.pos);
        // Face the way the body is carried, which is the car's travel (it may
        // be reversing); the roll somersaults forward from there.
        let horizontal = v.vel - up * v.vel.dot(up);
        let heading = if horizontal.length() > 0.1 { horizontal.dot(east).atan2(horizontal.dot(north)) } else { v.yaw };
        let vel = v.vel + right * (side * character::CAR_EXIT_SIDE) + up * character::CAR_EXIT_UP;
        let safe = character::safe_point(&self.world, spot).unwrap_or(spot);
        let car_speed = v.vel.length();
        // The car is nobody's now: it coasts, the steering returns to centre
        // and there is no brake or throttle.
        v.steer = 0.0;
        v.brake = 0.0;
        v.handbrake = false;
        v.load = 0.0;
        self.last_car = Some(v);
        self.character.pos = spot + up * 0.12;
        self.character.vel = vel;
        self.character.yaw = heading.rem_euclid(std::f64::consts::TAU);
        self.character.grounded = false;
        self.character.air = 1.0;
        self.character.last_safe = safe;
        self.character.fall = None;
        self.character.car_bailout = Some(character::CarBailout::new());
        self.character.spawn_grace = 0.0;
        self.mode = Mode::Walk;
        // The roll is the point: show it rather than the inside of a hood.
        self.car_bailout_restore_view = self.ground_first_person;
        self.ground_first_person = false;
        self.cam_yaw = self.character.yaw;
        self.cam_pitch = 0.0;
        self.cam_pos = self.character.eye();
        {
            let (e, n, _) = geo::enu(self.character.pos);
            self.cam_dir = e * self.cam_yaw.sin() + n * self.cam_yaw.cos();
        }
        self.status = t!("ground.car_bailout").into();
        self.status_until = self.real + 3.0;
        if let Some(a) = &self.audio {
            a.event(audio::Event::Scrape(0.7));
        }
        if self.car_bailout_at.is_some() {
            println!("car bailout: left the car at {:.0} km/h", car_speed * 3.6);
        } else if self.bailout_at.is_some() {
            println!("bailout: left the moving car at {:.0} km/h", car_speed * 3.6);
        }
    }

    /// Leave the aircraft in flight: open the canopy or door, or pull the
    /// ejection seat, and hand the body to the freefall controller. The
    /// aircraft is left flying with nobody aboard.
    pub(crate) fn bail_out(&mut self) {
        if self.mode != Mode::Fly || self.crashed {
            return;
        }
        if self.plane.on_ground {
            self.exit_aircraft();
            return;
        }
        self.cancel_cockpit_input();
        let exit = bailout::exit_for(self.spec);
        let up = self.plane.pos.normalize();
        let forward = self.plane.forward();
        let right = self.plane.right();
        let eye = self.plane.model_pos() + self.plane.rot * self.spec.eye.as_dvec3();
        let pos = match exit {
            bailout::Exit::Eject => eye - up * 0.9,
            bailout::Exit::Door | bailout::Exit::Jump => eye - up * 1.2 + right * 0.9,
        };
        let vel = bailout::launch_velocity(exit, self.plane.vel, right, up, forward);
        let (e, n, _) = geo::enu(self.plane.pos);
        let heading = forward.dot(e).atan2(forward.dot(n)).rem_euclid(std::f64::consts::TAU);
        let (lat, lon, alt) = geo::pos_to_lla(self.plane.pos);
        let agl = self.world.ground(lat, lon).map_or(alt, |g| alt - g.h);

        // An open canopy or door is what the player leaves through.
        if self.model.pieces.iter().any(|p| p.anim.uses(airframe::Input::Canopy)) {
            self.plane.canopy_open = true;
        }
        // The empty aircraft keeps flying: the engine goes to idle and it is
        // banked gently away from the player, so it comes down clear of them.
        self.plane.throttle = 0.0;
        self.plane.hold = false;
        self.ap.disengage();
        self.plane_unmanned = true;
        self.plane_wrecked = false;
        self.unmanned_t = 0.0;
        // Bank on round the way it was already rolling, or to the right.
        self.unmanned_dir = if self.plane.omega.z >= 0.0 { 1.0 } else { -1.0 };

        self.character.pos = pos;
        self.character.vel = vel;
        self.character.yaw = heading;
        self.character.grounded = false;
        self.character.air = 1.0;
        self.character.spawn_grace = 0.0;
        self.character.wind = self.wx.steady(pos, agl.max(10.0));
        self.character.fall = Some(bailout::Fall::new(exit, heading));
        self.character.last_safe = character::safe_point(&self.world, pos).unwrap_or(self.character.home);
        self.mode = Mode::Fall;
        self.cam_yaw = heading;
        self.cam_pitch = -0.95;
        self.cam_pos = self.character.eye() - forward * 1.5 - up * 4.0;
        self.cam_dir = forward;
        self.cam_look = self.character.eye();
        self.status = match exit {
            bailout::Exit::Eject => t!("ground.bailout_eject").into(),
            bailout::Exit::Door => t!("ground.bailout_door").into(),
            bailout::Exit::Jump => t!("ground.bailout_jump").into(),
        };
        self.status_until = self.real + 5.0;
        if let Some(a) = &self.audio {
            a.event(audio::Event::Snap(1.0));
        }
        if self.bailout_at.is_some() {
            println!("bailout: {} at {agl:.0} m AGL", match exit { bailout::Exit::Eject => "ejected", bailout::Exit::Door => "out the door", bailout::Exit::Jump => "jumped" });
        }
    }

    /// Advance the player out of an aircraft: freefall, the canopy and the
    /// landing. The empty aircraft is stepped with the flight physics, so a
    /// crash while the player is under canopy still makes a wreck and a bang.
    pub(crate) fn step_fall(&mut self, dt: f64) {
        let c = self.foot_controls();
        let fall_pos = self.character.pos;
        let (lat, lon, alt) = geo::pos_to_lla(fall_pos);
        let agl = self.world.ground(lat, lon).map_or(alt, |g| alt - g.h);
        self.character.wind = self.wx.steady(fall_pos, agl.max(10.0));
        let s = self.character.step(dt, &c, &self.world, &self.ground_weather());
        self.pad_jump = false;

        if s.chute_opened {
            if let Some(a) = &self.audio {
                a.event(audio::Event::Chute(1.0));
            }
            self.status = t!("ground.parachute_open").into();
            self.status_until = self.real + 3.0;
            if self.bailout_at.is_some() {
                println!("bailout: parachute open at {agl:.0} m AGL");
            }
        }

        if let Some(impact) = s.water {
            let (sla, slo, _) = geo::pos_to_lla(fall_pos);
            if let Some(a) = &self.audio {
                a.event(audio::Event::Splash((impact / 8.0).clamp(0.4, 1.8) as f32));
            }
            self.status = t!("ground.water_landing").into();
            self.status_until = self.real + 6.0;
            // With dry land within reach the body swims for it. Further out it
            // is washed ashore at the nearest dry land, and in open water it
            // is rescued to the nearest airfield, so a sea bailout always has
            // an outcome. A fatal impact has already respawned the body; it
            // is still got out of the water.
            if self.character.swimming && character::safe_point(&self.world, fall_pos).is_some() {
                self.character.health = self.character.health.max(1.0);
            } else if let Some(land) = character::safe_point(&self.world, fall_pos).or_else(|| character::safe_point(&self.world, self.character.home)) {
                self.character.swimming = false;
                self.character.pos = land;
                self.character.vel = DVec3::ZERO;
                self.character.last_safe = land;
                self.character.grounded = false;
                self.character.fall = None;
                self.character.health = self.character.health.max(1.0);
            } else {
                let db = airports::Db::get();
                let rescue = db.near(sla.to_degrees(), slo.to_degrees(), 2_000_000.0).into_iter().next().map(|(i, _)| {
                    let a = &db.apts[i as usize];
                    (a.lat, a.lon, a.elev as f64, a.code())
                }).or_else(|| db.apts.first().map(|a| (a.lat, a.lon, a.elev as f64, a.code())));
                if let Some((rla, rlo, rh, code)) = rescue {
                    self.place_character(rla, rlo, rh);
                    self.vehicle = None;
                    self.mode = Mode::Walk;
                    self.status = t!("ground.rescued_to_airfield", code).into();
                    self.status_until = self.real + 8.0;
                    if self.bailout_at.is_some() {
                        println!("bailout: rescued to {code}");
                    }
                } else {
                    self.character.pos = self.character.home;
                    self.character.vel = DVec3::ZERO;
                    self.character.last_safe = self.character.home;
                    self.character.fall = None;
                    self.character.health = self.character.health.max(1.0);
                    self.status = t!("ground.lost_at_sea").into();
                    self.status_until = self.real + 8.0;
                    if self.bailout_at.is_some() {
                        println!("bailout: lost at sea");
                    }
                }
            }
            self.finish_fall();
            if self.bailout_at.is_some() {
                println!("bailout: splashdown at {impact:.1} m/s ({:.4}, {:.4})", sla.to_degrees(), slo.to_degrees());
            }
            return;
        }

        if let Some(impact) = s.landed {
            if let Some(a) = &self.audio {
                a.event(audio::Event::Bump((impact / 6.0).clamp(0.2, 2.0) as f32));
            }
            if s.died {
                self.status = t!("ground.you_died_respawning").into();
                self.wasted();
            } else if s.damage > 0.0 {
                self.status = t!("ground.hard_landing", s.damage).into();
            } else {
                self.status = t!("ground.touchdown").into();
            }
            self.status_until = self.real + 3.0;
            self.finish_fall();
            if self.bailout_at.is_some() {
                println!("bailout: landed at {impact:.1} m/s, {:.0} damage, {:.0} health", s.damage, self.character.health);
            }
            return;
        }

        if s.died {
            self.wasted();
            self.finish_fall();
        }
    }

    /// Advance the character on foot and show what happened.
    pub(crate) fn step_walk(&mut self, dt: f64) {
        let c = self.foot_controls();
        let wx = self.ground_weather();
        let s = self.character.step(dt, &c, &self.world, &wx);
        self.pad_jump = false;
        // Footsteps: one sound per step, placed at the body and timed by the
        // stride phase in the character (surface class included).
        if !s.footsteps.is_empty() {
            if let Some(a) = &self.audio {
                let right = self.audio_right(self.cam_pos);
                let (gain, pan) = audio::emitter_gain_pan(self.cam_pos, right, self.character.pos);
                for surface in &s.footsteps {
                    if self.character.swimming {
                        a.event(audio::Event::Stroke { gain, pan });
                    } else {
                        a.event(audio::Event::Footstep { surface: *surface, gain, pan });
                    }
                }
            }
        }
        // In and out of the water.
        if s.entered_water && s.water.is_none() {
            if let Some(a) = &self.audio {
                a.event(audio::Event::Splash(0.6));
            }
            self.status = t!("ground.swimming").into();
            self.status_until = self.real + 3.0;
        }
        if s.left_water {
            self.status = t!("ground.out_of_water").into();
            self.status_until = self.real + 2.0;
        }
        // Traffic is solid: a car that runs into the body knocks it away, hurts
        // it, and brakes for a few seconds afterwards.
        let mut traffic = Vec::new();
        self.world.traffic_bodies_near(self.character.pos, 4.0, &mut traffic);
        self.wreck_bodies(self.character.pos, 4.0, &mut traffic);
        self.police_bodies(self.character.pos, 4.0, &mut traffic);
        let hit = self.character.hit_traffic(&traffic);
        if let Some(hit) = hit {
            self.world.brake_traffic(&hit.body);
            // Drained here by the HUD and the screen flash.
            self.flash.push((t!("ground.hit_by_car", hit.damage), self.real));
            self.status = t!("ground.hit_by_car", hit.damage).into();
            self.status_until = self.real + 2.5;
            if let Some(a) = &self.audio {
                a.event(audio::Event::Crash((hit.speed / 12.0).clamp(0.3, 1.2) as f32));
            }
        }
        if s.car_roll_started {
            if let Some(a) = &self.audio {
                a.event(audio::Event::Bump(0.8));
                a.event(audio::Event::Scrape(0.9));
            }
        }
        if self.car_bailout_restore_view && self.character.car_bailout.is_none() {
            self.ground_first_person = true;
            self.car_bailout_restore_view = false;
        }
        if s.died {
            self.status = t!("ground.you_died_respawning").into();
            self.status_until = self.real + 5.0;
            self.wasted();
        } else if s.damage > 0.0 && s.landed.is_some() {
            self.status = t!("ground.hard_landing", s.damage).into();
            self.status_until = self.real + 2.5;
        }
    }

    /// Advance the car, keep the character with it, and show what happened.
    pub(crate) fn step_drive(&mut self, dt: f64) {
        let c = self.car_controls();
        let wx = self.ground_weather();
        let Some(v) = self.vehicle.as_mut() else {
            self.mode = Mode::Walk;
            return;
        };
        let mut traffic = Vec::new();
        self.world.traffic_bodies_near(v.pos, 24.0, &mut traffic);
        let near = v.pos;
        self.wreck_bodies(near, 24.0, &mut traffic);
        self.police_bodies(near, 24.0, &mut traffic);
        let Some(v) = self.vehicle.as_mut() else { return };
        let was_water = v.water;
        let s = v.step(dt, &c, &self.world, &wx, &traffic);
        let (pos, yaw, speed, water) = (s.pos, s.yaw, s.speed, s.water);
        // A hit on a traffic car shoves it with the impulse the player's physics
        // worked out, so the other car moves too.
        for hit in &s.traffic_hits {
            if hit.body.kind == world::TrafficKind::Police {
                self.rammed_police(hit.body.index as u32, hit.speed, hit.velocity, hit.shove);
            } else {
                self.world.hit_traffic(&hit.body, hit.speed, hit.shove, hit.velocity);
            }
        }
        let impact = s.impacts.iter().map(|i| i.speed).fold(0.0, f64::max);
        let skid = c.handbrake && speed.abs() > 4.0 && self.real - self.last_skid > 0.55;
        if skid {
            self.last_skid = self.real;
        }
        if let Some(a) = &self.audio {
            for hit in &s.traffic_hits {
                if hit.notify && hit.speed > vehicle::SAFE_IMPACT {
                    a.event(audio::Event::Crash((hit.speed / 9.0).clamp(0.3, 2.0) as f32));
                }
            }
            if !s.traffic_hits.iter().any(|h| h.notify) && impact > vehicle::SAFE_IMPACT {
                a.event(audio::Event::Crash((impact / 12.0).clamp(0.4, 2.0) as f32));
            }
            if water && !was_water {
                a.event(audio::Event::Splash(1.2));
            }
            if skid {
                a.event(audio::Event::Scrape((speed.abs() / 20.0).clamp(0.2, 1.2) as f32));
            }
        }
        self.character.pos = pos;
        self.character.yaw = yaw;
        self.character.vel = DVec3::ZERO;
        self.character.grounded = true;
        self.character.last_safe = pos;
        if s.traffic_hits.iter().any(|h| h.notify && h.speed > vehicle::SAFE_IMPACT) {
            self.flash.push((t!("ground.traffic_collision").to_string(), self.real));
            self.status = t!("ground.traffic_collision").into();
            self.status_until = self.real + 2.0;
        } else if impact > vehicle::SAFE_IMPACT {
            self.flash.push((t!("ground.collision").to_string(), self.real));
            self.status = t!("ground.collision").into();
            self.status_until = self.real + 2.0;
        } else if water && !was_water {
            self.status = t!("ground.water_stall").into();
            self.status_until = self.real + 4.0;
        }
        // A car in the water does not float for long: once it has nearly
        // stopped, the driver climbs out and swims.
        if self.vehicle.as_ref().is_some_and(|v| v.water && v.sunk > 1.2 && v.vel.length() < 2.5) {
            self.exit_car();
            self.status = t!("ground.water_stall").into();
            self.status_until = self.real + 4.0;
        }
    }

    /// A car the player left while moving keeps its momentum: no driver, no
    /// throttle or brake, the normal car physics and traffic collisions, until
    /// friction or a wall stops it.
    pub(crate) fn step_unmanned_car(&mut self, dt: f64) {
        let Some(mut v) = self.last_car.take() else { return };
        // A car left in the water fills, settles lower and goes down.
        if v.water && v.vel.length() < 2.5 {
            v.sunk += dt;
            if v.sunk > 2.0 {
                let up = v.pos.normalize();
                v.pos -= up * (dt * 0.3);
                v.vel = DVec3::ZERO;
            }
            if v.sunk < 10.0 {
                self.last_car = Some(v);
            }
            return;
        }
        if v.speed().abs() < 0.05 && v.grounded {
            self.last_car = Some(v);
            return;
        }
        let mut traffic = Vec::new();
        self.world.traffic_bodies_near(v.pos, 24.0, &mut traffic);
        let s = v.step(dt, &vehicle::VehicleControls::default(), &self.world, &self.ground_weather(), &traffic);
        for hit in &s.traffic_hits {
            self.world.hit_traffic(&hit.body, hit.speed, hit.shove, hit.velocity);
        }
        self.last_car = Some(v);
    }

    /// A weapon-system event: status messages, the launch sound, and a
    /// missile's detonation in the particle system.
    pub(crate) fn weapon_event(&mut self, ev: weapons::Event, femit: &mut Vec<(DVec3, render::Particle)>) {
        use weapons::Refusal;
        match ev {
            weapons::Event::Locked => {
                self.status = t!("game.target_locked").into();
                self.status_until = self.real + 2.0;
            }
            weapons::Event::Lost => {}
            weapons::Event::Fired { station } => {
                if let Some(a) = &self.audio {
                    a.event(audio::Event::Missile(1.0));
                }
                let name = self.weapons.station(station).map_or("AIM-9", |s| s.spec.name);
                self.flash.push((t!("game.missile_away", name), self.real));
            }
            weapons::Event::Refused(why) => {
                let msg = match why {
                    Refusal::NotArmed => t!("game.master_arm_off_2"),
                    Refusal::NoPower => t!("game.weapons_no_power"),
                    Refusal::NoLock => t!("game.no_lock"),
                    Refusal::NoMissiles => t!("game.no_missiles"),
                    Refusal::NoWeapons => t!("game.no_weapons_on_this_aircraft"),
                    Refusal::NoTarget => t!("game.no_target"),
                };
                self.flash.push((msg.into(), self.real));
            }
            weapons::Event::Blast { pos, power, size, .. } => {
                let near = 1.0 / (1.0 + ((self.cam_pos - pos).length() as f32 / 500.0).powi(2));
                if let Some(a) = &self.audio {
                    a.boom(power * (0.2 + 0.8 * near));
                }
                // A ground blast startles the crowd; there is no ground weapon
                // yet, so aircraft ordnance is the live gunfire source.
                self.world.crowd_gunfire(pos);
                // The flash lights the aircraft for a moment and, if the hit
                // is close, gives the airframe a jolt.
                self.weapon_flash = Some((pos, power, self.real));
                if (self.cam_pos - pos).length() < 800.0 {
                    self.plane.dmg.vibe = self.plane.dmg.vibe.max(power * 1.5);
                }
                self.anchor_fx(pos);
                self.blast_fx(pos, power, size, femit);
            }
        }
    }

    /// The fireball and smoke of a missile going off (or a target being hit).
    pub(crate) fn blast_fx(&mut self, at: DVec3, power: f32, size: f32, femit: &mut Vec<(DVec3, render::Particle)>) {
        let up = at.normalize();
        let p = power.max(0.3);
        let k = (0.7 + 0.15 * size).min(1.5);
        let r = &mut self.rng;
        femit.push((at, render::Particle { life: 0.3, size0: 12.0 * p * k, size1: 52.0 * p * k, kind: crash::FLASH, alpha: 2.0 * p, ..Default::default() }));
        // The fireball: overlapping hot blobs, thrown on with the wreckage.
        for _ in 0..30 {
            let d = r.dir();
            femit.push((at, render::Particle {
                vel: (d * r.range(14.0, 50.0) * p.sqrt() + up.as_vec3() * r.range(2.0, 11.0)).into(),
                life: r.range(1.8, 4.0),
                size0: r.range(2.5, 5.5) * p * k,
                size1: r.range(10.0, 24.0) * p * k,
                temp: r.range(2.2, 3.2),
                kind: crash::GAS,
                drag: r.range(1.2, 2.0),
                buoy: r.range(6.0, 12.0),
                seed: r.f(),
                alpha: r.range(0.75, 1.0),
                ..Default::default()
            }));
        }
        // Burning fragments and sparks tearing out through the fireball.
        for _ in 0..40 {
            let d = (r.dir() + up.as_vec3() * 0.6).normalize_or_zero();
            femit.push((at, render::Particle {
                vel: (d * r.range(20.0, 85.0) * p.sqrt()).into(),
                life: r.range(0.6, 2.2),
                size0: r.range(0.06, 0.16),
                size1: 0.03,
                kind: crash::SPARK,
                drag: r.range(0.3, 0.9),
                seed: r.f(),
                alpha: r.range(0.6, 1.0),
                ..Default::default()
            }));
        }
        // The smoke column left behind, and the fire under it, lingering.
        for _ in 0..20 {
            let d = r.dir();
            femit.push((at, render::Particle {
                vel: (d * r.range(3.0, 14.0) * p.sqrt() + up.as_vec3() * r.range(1.0, 6.0)).into(),
                life: r.range(6.0, 12.0),
                size0: r.range(3.0, 6.0) * p * k,
                size1: r.range(14.0, 32.0) * p * k,
                kind: crash::GAS,
                drag: r.range(0.7, 1.3),
                buoy: r.range(2.0, 6.0),
                seed: r.f(),
                alpha: r.range(0.35, 0.6),
                ..Default::default()
            }));
        }
    }
}
