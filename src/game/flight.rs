//! Flight-side helpers: the aircraft swap, instruments and cockpit globals, the autopilot, the aircraft's own lights, cockpit hover state, birds and airport readiness.
//!
//! Part of `impl Game`, split out of main.rs; the struct and the frame loop stay there.
use super::super::*;

impl Game {
    pub(crate) fn set_aircraft(&mut self, spec: &'static aircraft::Spec) {
        if std::ptr::eq(spec, self.spec) {
            return;
        }
        self.head.rear = false;
        self.head.center_seat();
        self.restore_wreck_meshes();
        self.sheds.items.clear();
        self.contrails.clear();
        let next = match self.hangar.iter().position(|l| std::ptr::eq(l.spec, spec)) {
            Some(i) => self.hangar.swap_remove(i),
            None => match self.building.iter().position(|(s, _)| std::ptr::eq(*s, spec)) {
                // already building in the background: wait for that rather than start over
                Some(i) => {
                    let (_, rx) = self.building.swap_remove(i);
                    match rx.recv() {
                        Ok(m) => Loaded::upload(spec, m, &mut self.r),
                        Err(_) => Loaded::build(spec, &mut self.r),
                    }
                }
                None => Loaded::build(spec, &mut self.r),
            },
        };
        let old = Loaded {
            spec: self.spec,
            model: std::mem::replace(&mut self.model, next.model),
            piece_mesh: std::mem::replace(&mut self.piece_mesh, next.piece_mesh),
            group_mesh: std::mem::replace(&mut self.group_mesh, next.group_mesh),
            piece_cut: std::mem::replace(&mut self.piece_cut, next.piece_cut),
            piece_inner: std::mem::replace(&mut self.piece_inner, next.piece_inner),
            group_pivots: std::mem::replace(&mut self.group_pivots, next.group_pivots),
            plane_box: std::mem::replace(&mut self.plane_box, next.plane_box),
            lamps: std::mem::replace(&mut self.lamps, next.lamps),
        };
        self.hangar.push(old);
        self.spec = spec;
        self.cancel_cockpit_input();
        self.cockpit_controls = aircraft::cockpit_controls(spec, &self.model.pieces);
        self.pit_blocks = cockpit::blockers(&self.model.pieces);
        self.weapons.reset(spec, &self.model.pieces);
        self.cam_dist = spec.cam_dist;
        self.menu.aircraft = aircraft::index_of(spec);
        self.apply_livery();
    }

    /// Readings for the cockpit instruments and the state of the lights (see plane.wgsl).
    pub(crate) fn instruments(&self, agl: f64) -> [[f32; 4]; 6] {
        let p = &self.plane;
        let (_, lon, _) = geo::pos_to_lla(p.pos);
        let local = (self.utc + lon.to_degrees() / 15.0).rem_euclid(24.0) * 3600.0;
        let t = self.time;
        let strobe = { let s = t.rem_euclid(1.3); if s < 0.045 || (s > 0.16 && s < 0.2) { 1.0 } else { 0.0 } };
        let beacon = (1.0 - ((t * 1.1).rem_euclid(1.0) - 0.15).abs() * 7.0).max(0.0);
        let (mut g, card) = self.gauges.readings(p);
        // (The navigation lights, beacon and strobes run off the bus.)
        let (lit, pw) = if p.sys.powered() { (1000.0, 1.0) } else { (0.0, 0.0) };
        g[0][1] += self.radios.alt_error_ft(self.wx.qnh) as f32;
        if p.spec.id == 9 && p.sys.powered() {
            // The G650's attitude and heading come from its inertial reference
            // units, not the vacuum gyro and DG the gauges model: the aircraft's
            // own, as soon as the bus is powered (the IRS alignment is not simulated).
            let (e, n, u) = geo::enu(p.pos);
            let (f, r, up) = (p.forward(), p.right(), p.up());
            g[1][0] = f.dot(u).clamp(-1.0, 1.0).asin().to_degrees() as f32;
            g[1][1] = (-r.dot(u)).atan2(up.dot(u)).to_degrees() as f32;
            g[0][3] = f.dot(e).atan2(f.dot(n)).to_degrees().rem_euclid(360.0) as f32;
        }
        if self.spec.is_jet() {
            // The glass cockpit's engine and air data (b747/deck747.wgsl).
            let (_, _, h) = geo::pos_to_lla(p.pos);
            let mach = p.mach();
            let oat = 15.0 - 6.5 * h.clamp(0.0, 11000.0) / 1000.0;
            let tat = oat + (oat + 273.15) * 0.2 * mach * mach;
            let x = ((p.n1 - 0.2) / 0.82).clamp(0.0, 1.2);
            let running = if p.running { (p.n1 / 0.15).clamp(0.0, 1.0) } else { 0.0 };
            // (The Hornet's two F404s: hotter and thirstier for their size, 4.9 t of fuel inside.
            // The Phantom's J79 turbojets: about 250 C idling, 650 C at military power.
            // The Raptor's F119s are taken to run like the Hornet's.
            // Concorde's Olympus 593 turbojets: about 350 C idling, 750 C flat out.
            // The Blackbird's J58s: about 400 C idling, 795 C at military power and in afterburner.
            // The G650's BR725s show ITT: taken as about 440 C idling and 870 C at take-off
            // power, an estimate (no published figures found).)
            let (idle_t, rise) = match self.spec.id { 2 | 4 => (400.0, 380.0), 3 => (250.0, 330.0), 6 => (350.0, 400.0), 7 => (80.0, 740.0), 9 => (440.0, 430.0), _ => (440.0, 200.0) };
            let egt = oat + (idle_t - oat + rise * x.powf(1.4)) * running;
            // Fuel flow per engine (kg/h) and the fuel on board (kg), from the engines' burn.
            let n_eng = match &self.spec.engine { aircraft::Engine::Fan(f) => f.n as f64, _ => 1.0 };
            let ff = p.fuel_flow * 3600.0 / n_eng;
            let fuel = p.fuel;
            let _ = x;
            let u = p.pos.normalize();
            let gs = (p.vel - u * p.vel.dot(u)).length() * 1.94384;
            return [
                g[0],
                g[1],
                [p.n1 as f32, egt as f32, ff as f32, fuel as f32],
                [mach as f32, gs as f32, (agl * 3.28084) as f32, tat as f32],
                [p.throttle as f32, local as f32, p.gear as f32, p.flap_deg() as f32],
                [lit + card.rem_euclid(360.0), strobe * pw, beacon as f32 * pw, if (if matches!(self.spec.id, 0 | 9) { p.landing_lights } else { p.gear_down }) && p.sys.powered() { 1.0 } else { 0.0 }],
            ];
        }
        // Row 5's first slot carries the nav lights (on above 1000) and the compass card.
        [
            g[0],
            g[1],
            g[2],
            g[3],
            [g[4][0], local as f32, p.gear as f32, p.flap_deg() as f32],
            [lit + card.rem_euclid(360.0), strobe * pw, beacon as f32 * pw, if (if matches!(self.spec.id, 0 | 10) { p.landing_lights } else { p.gear_down }) && p.sys.powered() { 1.0 } else { 0.0 }],
        ]
    }

    /// The flown aircraft's outside lights: a glow sprite on each lens
    /// (lights.wgsl, as the traffic has), and the landing lights' beams
    /// (Globals `spot`, common.wgsl `spot_light`). `p5` is the lights' state
    /// (instruments row 5: nav on, strobe, beacon, landing).
    pub(crate) fn own_lights(&self, base: &Mat4, pose: &[Mat4], p5: [f32; 4], g: &mut render::Globals, out: &mut Vec<airfield::Light>) {
        use airfield::{L_GREEN, L_RED, L_STROBE, L_WHITE};
        use airframe::lamp;
        let dm = &self.plane.dmg;
        let big = self.spec.span > 30.0;
        let nav = if p5[0] >= 999.0 { 1.0 } else { 0.0 };
        let mut beam: [(Vec3, f32); 2] = [(Vec3::ZERO, 0.0); 2];
        let mut beam_dir = Vec3::ZERO;
        let bend = self.plane.wing_bend();
        let mid = {
            let xs: Vec<f32> = self.lamps.iter().filter(|l| l.id == lamp::LANDING as u32 && l.at.x.abs() > 0.5).map(|l| l.at.x).collect();
            xs.iter().sum::<f32>() / xs.len().max(1) as f32
        };
        for l in &self.lamps {
            let p = &self.model.pieces[l.piece];
            if dm.hidden(p) || !dm.tears_for(p).iter().all(|t| t.keeps(l.at)) {
                continue;
            }
            let m = *base * pose[l.piece];
            // (a wingtip light rides on the bent wing, as plane.wgsl bends it)
            let mut b = pose[l.piece].transform_point3(l.at);
            b.y += b.x * b.x * match p.group {
                airframe::G_LWING => bend[0],
                airframe::G_RWING => bend[1],
                _ => 0.0,
            };
            let at = base.transform_point3(b);
            let fwd = m.transform_vector3(Vec3::NEG_Z).normalize();
            let right = m.transform_vector3(Vec3::X).normalize();
            // The navigation lights show only in their sectors: red ahead and
            // out to the left, green to the right, white behind; each fades
            // out a little past 90 degrees from the middle of its sector, so
            // all show from above and below (lights.wgsl).
            let (inten, col, dir, spread) = match l.id as f32 {
                lamp::NAV_RED => (40.0 * nav, L_RED, (fwd - right).normalize(), -0.35),
                lamp::NAV_GREEN => (40.0 * nav, L_GREEN, (fwd + right).normalize(), -0.35),
                lamp::TAIL => (25.0 * nav, L_WHITE, -fwd, -0.35),
                lamp::STROBE => (1600.0 * p5[1], L_STROBE, Vec3::ZERO, 0.0),
                lamp::BEACON => (160.0 * p5[2], L_RED, Vec3::ZERO, 0.0),
                _ => (if big { 6000.0 } else { 3000.0 } * p5[3], L_WHITE, fwd, 0.86),
            };
            if l.id == lamp::LANDING as u32 && p5[3] > 0.0 && l.at.x.abs() > 0.5 {
                let k = (l.at.x > mid) as usize;
                beam[k].0 += at;
                beam[k].1 += 1.0;
                beam_dir = fwd;
            }
            if inten > 0.0 && out.len() < render::MAX_DYN_LIGHTS {
                out.push(airfield::Light { pos: at.into(), inten, dir: dir.into(), spread, col: [col[0], col[1], col[2], 3], fx: [0, 0, 255, 1] });
            }
        }
        // The beams: aimed a little below the aircraft's axis, as they are
        // set to light the runway ahead in the flare; per side about 3e5 cd
        // on an airliner, 1e5 on a light aircraft (Globals units: cd / 1e4 /
        // pi), times 60: MOON_E is far brighter than the real moon, and the
        // beams graze the runway, so true-to-life ones would hardly show
        // against moonlit pavement.
        if beam_dir != Vec3::ZERO {
            let up = (*base * pose[0]).transform_vector3(Vec3::Y).normalize();
            let dir = (beam_dir - up * 0.11).normalize();
            let per_side = if big { 3.0e5 } else { 1.0e5 } / 1.0e4 / std::f32::consts::PI * 60.0;
            let n = beam.iter().filter(|b| b.1 > 0.0).count() as f32;
            for (i, b) in beam.iter().enumerate() {
                if b.1 > 0.0 {
                    let at = b.0 / b.1;
                    g.spot[i] = [at.x, at.y, at.z, per_side * 2.0 / n];
                }
            }
            g.spot[2] = [dir.x, dir.y, dir.z, 14f32.to_radians().cos()];
        }
    }

    pub(crate) fn airport_ready(&mut self, idx: u32, g: Option<Arc<airports::Geo>>, runway: Option<String>, approach: bool, keep_local: bool) {
        let a = &airports::Db::get().apts[idx as usize];
        let local = if keep_local { (self.utc + geo::pos_to_lla(self.plane.pos).1.to_degrees() / 15.0).rem_euclid(24.0) } else { self.menu.hour };
        self.utc = (local - a.lon / 15.0).rem_euclid(24.0);
        if self.mode == Mode::Menu {
            self.loading = Some(Loading::new(self.real));
        }
        self.mode = Mode::Fly;
        self.plane_visible = true;
        self.menu.starting = false;
        self.status_until = self.real + 12.0;
        let Some(g) = g.filter(|g| !g.runways.is_empty()) else {
            // Nothing on the map to land on: overhead instead.
            self.respawn(a.lat.to_radians(), a.lon.to_radians(), a.elev as f64 + 450.0, self.heading);
            self.status = t!("game.no_runway_layout_on_the", a.code(), a.name);
            return;
        };
        let want = runway.as_deref().map(airports::norm_ident);
        let pick = want.as_ref().and_then(|w| g.runways.iter().enumerate().find_map(|(ri, r)| (0..2).find(|e| airports::norm_ident(&r.ident[*e]) == *w).map(|e| (ri, e))));
        let (ri, e) = pick.or_else(|| g.active(self.wx.wind_from as f32, (self.wx.wind * 1.94384) as f32)).unwrap_or((0, 0));
        let r = &g.runways[ri];
        let (thr, dir) = r.end(e);
        let heading = (dir.x as f64).atan2(dir.y as f64);
        if approach {
            let d = if r.len > 1500.0 { 7000.0 } else { 4500.0 };
            let p = thr - dir * d;
            let (lat, lon) = g.lla(p);
            let alt = g.h(thr) as f64 + (d + airports::aim_dist(r.len)) as f64 * 3f64.to_radians().tan();
            // Approach speed (70 kt in the light single), approach flaps, gear
            // down, trimmed down a 3 degree glide.
            let (v, notch) = self.spec.approach;
            self.respawn_at(lat, lon, alt, heading, v);
            self.plane.configure(notch, true, v * 3f64.to_radians().sin());
            self.status = t!("game.final_approach_runway_nm", a.code(), a.name, r.ident[e], d / 1852.0);
            // NAV 1 on the runway's ILS, as a crew would have it set up.
            let (la, lo, _) = geo::pos_to_lla(self.plane.pos);
            if let Some((st, _)) = nav::near(la.to_degrees(), lo.to_degrees(), 20_000.0, nav::Kind::Ils).into_iter().find(|(s, _)| s.name == a.ident && s.ident == r.ident[e]) {
                self.radios.tune_nav(st, self.plane.pos);
            }
        } else {
            let start = if e == 0 { r.a } else { r.b } + dir * 25.0;
            let (lat, lon) = g.lla(start);
            // On a sloping runway it stands nose up (or down) with the slope.
            let pitch = ((g.h(start + dir * 3.0) - g.h(start - dir * 3.0)) / 6.0).atan() as f64;
            self.respawn_ground(lat, lon, g.h(start) as f64, heading, pitch);
            self.status = t!("game.runway_m_m", a.code(), a.name, r.ident[e], r.len, r.width);
        }
    }

    /// The state a cockpit control is in, for the label beside the mouse.
    pub(crate) fn hot_state(&self, id: &str) -> Option<String> {
        let p = &self.plane;
        let on_off = |b: bool| if b { "ON" } else { "OFF" };
        Some(match id {
            "master" => on_off(p.sys.elec.master).into(),
            "ignition" if self.spec.is_jet() => format!("{}{}", if p.ignition { "RUN" } else { "CUTOFF" }, if p.starter_on || p.cranking { " · START" } else { "" }),
            "ignition" => format!("{}{}", on_off(p.ignition), if p.starter_on || p.cranking { " · START" } else { "" }),
            "fuel_control_l" | "fuel_control_r" | "battery_l" | "battery_r" => {
                let fuel = id.starts_with("fuel");
                let on = p.pair_on(!fuel as usize, id.ends_with("_r") as usize);
                if fuel {
                    format!("{}{}", if on { "RUN" } else { "CUTOFF" }, if p.ignition && (p.starter_on || p.cranking) { " · START" } else { "" })
                } else { on_off(on).into() }
            }
            "starter" => if p.starter_on || p.cranking { "START" } else if p.running { "RUNNING" } else { "OFF" }.into(),
            "speedbrake" if self.spec.chute.is_none() => if p.speedbrake > 0.0 { t!("game.extended") } else { t!("game.retracted") }.into(),
            "ap" => on_off(self.ap.on).into(),
            "ap_hdg" | "ap_hdg_right" => format!("HDG {:03.0}°", self.ap.hdg.rem_euclid(360.0)),
            "ap_alt" | "ap_alt_up" => format!("ALT {:.0} ft", self.ap.alt * 3.28084),
            "ap_nav" | "ap_apr" => {
                let m = if id == "ap_nav" { autopilot::Lat::Nav } else { autopilot::Lat::Apr };
                if !self.ap.on || self.ap.lat != m { "OFF".into() } else if self.ap.nav_cap { "ON".into() } else { t!("game.armed").into() }
            }
            "ap_vs" | "ap_vs_up" => format!("VS {:+.0} ft/min{}", self.ap.vs * 196.85, if self.ap.on && self.ap.vert == autopilot::Vert::Vs { "" } else { " (off)" }),
            "ap_at" | "ap_spd_up" => format!("A/T {} · {:.0} kt", on_off(self.ap.at), self.ap.spd * 1.943_84),
            "parking_brake" => on_off(p.parking_brake).into(),
            "mixture_rich" => format!("{:.0} %", p.mixture * 100.0),
            "throttle_up" => format!("{:.0} %", p.throttle * 100.0),
            "flaps_up" if self.spec.lever.is_some() => self.spec.lever.as_ref()?.notch(p.flap_set).into(),
            "speedbrake" if self.spec.chute.is_some() => if p.chute_spent { "JETTISONED" } else if p.speedbrake > 0.0 { "DEPLOYED" } else { "PACKED" }.into(),
            "flaps_up" => format!("{:.0}°", self.spec.flaps.get(p.flap_set as usize).copied().unwrap_or(0.0)),
            "trim_down" => format!("{:+.1}°", p.trim.to_degrees()),
            "obs_right" => format!("OBS {:03.0}°", self.radios.obs),
            "gear" => if p.gear_down { t!("game.down") } else { t!("game.up") }.into(),
            "prop_up" => format!("{:.0} RPM", 1800.0 + 900.0 * p.propeller),
            "cowl_open" => format!("{:.0} %", p.cowl_flaps * 100.0),
            "landing_lights" => on_off(p.landing_lights).into(),
            "fuel_valve" | "fuel_next" => match p.fuel_selector {
                plane::FuelSelector::Center if std::ptr::eq(self.spec, &aircraft::dr400::SPEC) => "MAIN",
                plane::FuelSelector::Center => "BOTH",
                plane::FuelSelector::Right => "RIGHT",
                plane::FuelSelector::Left => "LEFT",
                plane::FuelSelector::Off => "OFF",
            }.into(),
            "nav_next" => self.radios.nav.as_ref().map(|s| format!("{} {}", s.freq_text(), s.label())).unwrap_or_else(|| "OFF".into()),
            "adf_next" => self.radios.adf.as_ref().map(|s| format!("{} {}", s.freq_text(), s.label())).unwrap_or_else(|| "OFF".into()),
            "baro_qnh" => format!("{:.0} hPa", self.radios.setting(self.wx.qnh)),
            _ => return None,
        })
    }

    /// The flight panel's radios: NAV 1 (VOR or ILS) and the ADF tuned from
    /// the stations around, the OBS, and the altimeter setting.
    /// The autopilot flies, if engaged: its stick and throttle replace the
    /// pilot's (whose small inputs add to them; a firm one disconnects it).
    pub(crate) fn autopilot(&mut self, dt: f64, c: &mut Controls) {
        // (Scripted presses: --ap.)
        while let Some(k) = self.ap_script.iter().position(|(t, _)| self.real >= *t) {
            let (_, m) = self.ap_script.remove(k);
            match m.as_str() {
                "ap" => self.ap_toggle(),
                "hdg" => self.ap_lat(autopilot::Lat::Hdg),
                "nav" => self.ap_lat(autopilot::Lat::Nav),
                "apr" => self.ap_lat(autopilot::Lat::Apr),
                "alt" => self.ap_vert(autopilot::Vert::Alt),
                "vs" => self.ap_vert(autopilot::Vert::Vs),
                "at" => self.ap.at = !self.ap.at,
                _ => {}
            }
        }
        if !self.ap.on || dt <= 0.0 || self.mode != Mode::Fly || self.pause_open {
            return;
        }
        if self.crashed {
            self.ap_disconnect(None);
            return;
        }
        let s = autopilot::State::of(&self.plane);
        let r = {
            let nav = self.radios.nav.as_ref().map(|st| autopilot::Nav { st, reading: nav::nav_reading(st, self.radios.obs, self.plane.pos), obs: self.radios.obs });
            self.ap.step(&s, &self.plane, nav.as_ref(), (c.pitch, c.roll), dt)
        };
        match r {
            Ok(o) => {
                c.pitch = o.pitch;
                c.roll = o.roll;
                if let Some(t) = o.throttle_set {
                    // The throttle keys take the power back from the autothrottle.
                    if c.throttle != 0.0 {
                        self.ap.at = false;
                    } else {
                        c.throttle_set = Some(t);
                    }
                }
            }
            Err(why) => self.ap_disconnect(Some(why)),
        }
    }

    pub(crate) fn cockpit_globals(&self, agl: f64) -> [[f32; 4]; 12] {
        let p = &self.plane;
        let (lat, lon, h) = geo::pos_to_lla(p.pos);
        let (east, north, up) = geo::enu(p.pos);
        let gs = (p.vel - up * p.vel.dot(up)).length() * 1.94384;
        let hdg = p.forward().dot(east).atan2(p.forward().dot(north));
        let mut data = [[0.0; 4]; 12];
        data[0] = [(self.radios.setting(self.wx.qnh) * 0.029529983 * 100.0) as f32,
            ((h * 3.28084 + (1013.25 - self.wx.qnh) * 27.3) / 100.0) as f32,
            gs as f32, (p.spec.fuel_kg / 0.72 / 3.785 / 2.0) as f32];
        let adf = self.radios.adf.as_ref().and_then(|s| nav::adf_bearing(s, p.pos, hdg.to_degrees())).filter(|_| p.sys.powered());
        data[1] = [self.radios.nav.as_ref().map(|s| s.freq_khz as f32 / 1000.0).unwrap_or(0.0),
            self.radios.adf.as_ref().map(|s| s.freq_khz as f32).unwrap_or(0.0), adf.unwrap_or(0.0) as f32, if adf.is_some() { 1.0 } else { 0.0 }];
        data[2] = [self.gauges.cylinder_head_f(), ((p.trim + 0.05) / 0.29) as f32, if p.sys.powered() { 1.0 } else { 0.0 }, p.engine_hours as f32];
        let plot = |pos: DVec3| { let v = pos - p.pos; [v.dot(east) as f32 / 18520.0, v.dot(north) as f32 / 18520.0, 1.0, 0.0] };
        if let Some(st) = &self.radios.nav { data[3] = plot(st.pos()); }
        // (row 3's last slot: the fuel flow in US gal/h, for the Bonanza's gauge)
        data[3][3] = (p.fuel_flow * 3600.0 / 0.72 / 3.785) as f32;
        for (dst, (st, _)) in data[4..8].iter_mut().zip(nav::near(lat.to_degrees(), lon.to_degrees(), 18520.0, nav::Kind::Vor).iter().take(4)) { *dst = plot(st.pos()); }
        // Rows 8-11: what the glass cockpits show of the autopilot and the
        // systems (common.wgsl `Globals::cockpit`, deck650.wgsl).
        {
            use autopilot::{Lat, Vert};
            let ap = &self.ap;
            let bit = |b: bool, v: u32| if b { v } else { 0 };
            let bits = bit(ap.on, 1) | bit(ap.at, 2)
                | match ap.lat { Lat::Roll => 0, Lat::Hdg => 4, Lat::Nav => 8, Lat::Apr => 16 }
                | match ap.vert { Vert::Pitch => 0, Vert::Alt => 32, Vert::Vs => 64, Vert::Gs => 128 }
                | bit(ap.nav_cap, 256) | bit(ap.gs_cap, 512) | bit(ap.alt_cap, 1024) | bit(ap.slow, 2048) | bit(ap.fast, 4096);
            data[8] = [bits as f32, ap.hdg.rem_euclid(360.0) as f32, (ap.alt * 3.28084) as f32, (ap.spd * 1.943_84) as f32];
            data[9] = [(ap.vs * 196.85) as f32, p.trim.to_degrees() as f32, p.speedbrake as f32, p.spoilers as f32];
            let flags = bit(p.running, 1) | bit(p.starter_on, 2) | bit(p.ignition, 4) | bit(p.sys.powered(), 8) | bit(p.on_ground, 16) | bit(p.parking_brake, 32);
            data[10] = [p.reverser as f32, flags as f32, p.toe_brake[0].max(p.toe_brake[1]) as f32, (p.alpha / p.stall_alpha().max(0.01)) as f32];
            // The cabin: held near the field's height on the ground and low,
            // scheduled to about 4,850 ft at 51,000 ft (an estimate, not the
            // real pressurisation schedule). The speed trend: the along-path
            // acceleration (the accelerometers' specific force less gravity)
            // carried 6 s ahead.
            let alt_ft = h * 3.28084;
            let agl_ft = agl * 3.28084;
            let k = ((agl_ft - 500.0) / 3000.0).clamp(0.0, 1.0);
            let cabin = alt_ft + (alt_ft * 0.095 - alt_ft).min(0.0) * k;
            let air = p.vel - p.wind;
            let acc = p.rot * p.sf - up * 9.81;
            let trend = if air.length() > 1.0 { acc.dot(air.normalize()) * 6.0 * 1.943_84 } else { 0.0 };
            data[11] = [p.sys.elec.volts as f32, p.sys.elec.amps as f32, cabin as f32, trend as f32];
        }
        data
    }

    /// Particles live in a frame anchored near the action; move it if the action has moved on.
    /// Advances the birds (birds.rs) around the camera; returns their strikes.
    pub(crate) fn step_birds(&mut self, dt: f64) -> Vec<birds::Strike> {
        let level = self.birds_level.unwrap_or(self.gfx_eff.birds);
        let sun = self.sun_dir();
        let (utc, doy, rain, conv) = (self.utc, self.doy, self.wx.rain as f64, self.wx.convection());
        let world = &self.world;
        let wx = &self.wx;
        let ground = |p: DVec3| {
            let (la, lo, _) = geo::pos_to_lla(p);
            world.ground(la, lo).map(|g| g.h)
        };
        let place = |p: DVec3| {
            let (la, lo, _) = geo::pos_to_lla(p);
            world.ground(la, lo)?;
            // The share of water round about: the point and eight more 800 m out.
            let (e, n, _) = geo::enu(p);
            let mut wet = 0;
            let mut seen = 0;
            for k in 0..9 {
                let a = k as f64 * std::f64::consts::TAU / 8.0;
                let q = if k == 8 { p } else { p + (e * a.sin() + n * a.cos()) * 800.0 };
                let (qa, qo, _) = geo::pos_to_lla(q);
                if let Some(g) = world.ground(qa, qo) {
                    seen += 1;
                    wet += g.water as i32;
                }
            }
            Some(birds::Place {
                lat: la.to_degrees(),
                doy,
                hour: (utc + lo.to_degrees() / 15.0).rem_euclid(24.0),
                sun: p.normalize().dot(sun),
                water: if seen > 0 { wet as f64 / seen as f64 } else { 0.0 },
                convection: conv,
                rain,
            })
        };
        let t = self.time;
        let thermal = |p: DVec3, agl: f64| wx.thermal(p, agl, t);
        let wind = |p: DVec3, agl: f64| wx.steady(p, agl);
        let env = birds::Env { place: &place, ground: &ground, thermal: &thermal, wind: &wind };
        // (The aircraft's shape for the strike test, made once per type.)
        if self.bird_shape.0 != self.spec.keys[0] {
            self.bird_shape = (self.spec.keys[0], birds::Shape::of(self.spec));
        }
        let plane = birds::Aircraft {
            pos: self.focus_pos(),
            vel: self.plane.vel,
            rot: self.plane.rot,
            shape: &self.bird_shape.1,
            flying: !self.crashed && self.mode == Mode::Fly,
        };
        // (Last frame's camera: this frame's is placed after the physics.)
        self.birds.step(dt, self.prev_cam, level, &plane, &env)
    }
}
