//! Menus, pages and on-screen overlays drawn with egui: the main and pause menus, the flight panel's pages, the ground HUD and the cockpit hover overlay.
//!
//! Part of `impl Game`, split out of main.rs; the struct and the frame loop stay there.
use super::super::*;

impl Game {
    /// The loading screen over the scene (which goes on loading under it):
    /// the aircraft, where it is going and the weather there, a progress bar
    /// and a tip, fading out once done.
    pub(crate) fn loading_overlay(&mut self, ctx: &egui::Context) {
        use egui::{Align2, Color32, FontId};
        let Some(l) = self.loading.clone() else { return };
        let prep = self.r.aircraft_prep();
        let a = match l.done {
            Some(d) => (1.0 - (self.real - d) / Loading::FADE).clamp(0.0, 1.0) as f32,
            None => 1.0,
        };
        let screen = ctx.content_rect();
        let spec = self.spec;
        let tex = self.still(ctx, spec);
        let fade = |c: Color32| c.gamma_multiply(a);
        egui::Area::new(egui::Id::unique("loading")).order(egui::Order::Foreground).fixed_pos(screen.min).show(ctx, |ui| {
            let p = ui.painter();
            p.rect_filled(screen, 0.0, fade(Color32::from_rgb(8, 11, 16)));
            let c = screen.center();
            // The aircraft, as on the start screen.
            let w = (screen.width() * 0.5).min(680.0);
            let pic = egui::Rect::from_center_size(c - egui::vec2(0.0, w * 0.30), egui::vec2(w, w * 392.0 / 680.0));
            egui::Image::new(&tex).tint(Color32::WHITE.gamma_multiply(a)).paint_at(ui, pic);
            let mut y = pic.bottom() + 18.0;
            let mut line = |s: &str, size: f32, col: Color32| {
                p.text(egui::pos2(c.x, y), Align2::CENTER_TOP, s, FontId::proportional(size), fade(col));
                y += size + 10.0;
            };
            line(spec.name, 26.0, Color32::WHITE);
            if !self.status.is_empty() {
                line(&self.status, 15.0, menu::ACCENT);
            }
            let wx = t!("game.wind_kt_qnh_hpa", self.wx.wind_from.rem_euclid(360.0), self.wx.wind * 1.94384, self.wx.qnh);
            line(&wx, 14.0, Color32::from_gray(170));
            // Progress.
            let bar = egui::Rect::from_center_size(egui::pos2(c.x, y + 16.0), egui::vec2(w.min(460.0), 6.0));
            p.rect_filled(bar, menu::R_WIDGET, fade(Color32::from_gray(45)));
            let mut done = bar;
            done.set_width(bar.width() * l.frac as f32);
            p.rect_filled(done, menu::R_WIDGET, fade(menu::ACCENT));
            y = bar.bottom() + 12.0;
            let what = if l.done.is_some() { t!("game.ready").to_string() } else { t!("game.loading_the_scenery").to_string() };
            p.text(egui::pos2(c.x, y), Align2::CENTER_TOP, what, menu::caption(), fade(Color32::from_gray(150)));
            // The aircraft's shaders, if they are still being compiled.
            if let Some(prep) = prep {
                draw_prep(p, egui::pos2(c.x, y + 40.0), w.min(460.0), prep, self.real, a, false);
            }
            // A tip, and how to skip.
            let tip = tr_en(LOADING_TIPS[l.tip % LOADING_TIPS.len()]);
            p.text(egui::pos2(c.x, screen.bottom() - 70.0), Align2::CENTER_TOP, tip, menu::body(), fade(Color32::from_gray(200)));
            p.text(egui::pos2(c.x, screen.bottom() - 40.0), Align2::CENTER_TOP, t!("game.enter_or_click_skip"), menu::caption(), fade(Color32::from_gray(110)));
        });
        // A click skips it too.
        if l.done.is_none() && ctx.input(|i| i.pointer.any_click()) {
            self.finish_loading();
        }
    }

    /// The cockpit control under the mouse: a ring round it, what it is, how
    /// it is set, and the pointing hand.
    ///
    /// Looking about with the pad it is the middle of the view that points:
    /// a faint dot there once a control is near it, filling in on one, and
    /// beside it the pad buttons that work the control.
    pub(crate) fn hotspot_overlay(&self, ctx: &egui::Context) {
        use egui::{Align2, Color32, FontId};
        let screen = ctx.content_rect();
        if self.mouse_captured {
            let p = ctx.layer_painter(egui::LayerId::new(egui::Order::Foreground, egui::Id::new("cockpit aim dot")));
            let c = screen.center();
            p.circle_filled(c, 2.5, Color32::from_white_alpha(220));
            p.circle_stroke(c, 6.0, egui::Stroke::new(1.0, Color32::from_black_alpha(180)));
        }
        let aim = self.pad_aim_at();
        if let Some((on, near)) = aim {
            if near > 0.0 {
                let painter = ctx.layer_painter(egui::LayerId::background());
                let c = screen.center();
                // (Faint at the edge of the range, firmer as it closes in.)
                let a = 0.35 + 0.45 * near;
                if on.is_some() {
                    painter.circle_filled(c, 5.0, Color32::from_rgba_unmultiplied(255, 210, 90, 220));
                    painter.circle_stroke(c, 5.0, egui::Stroke::new(1.0, Color32::from_black_alpha(140)));
                } else {
                    painter.circle_filled(c, 4.5, Color32::from_white_alpha((a * 255.0) as u8));
                    painter.circle_stroke(c, 4.5, egui::Stroke::new(1.0, Color32::from_black_alpha((a * 160.0) as u8)));
                }
            }
        }
        let Some(i) = (match aim { Some((on, _)) => on, None => self.hotspot_under_mouse() }) else { return };
        let Some((vp, cam)) = self.live_view else { return };
        if aim.is_none() {
            ctx.set_cursor_icon(egui::CursorIcon::PointingHand);
        }
        let h = self.cockpit_hotspots(&self.plane.pose(&self.model.pieces))[i];
        let to_screen = |b: Vec3| -> Option<egui::Pos2> {
            let w = self.plane.model_pos() + self.plane.rot * b.as_dvec3();
            let c = vp * (w - cam).as_vec3().extend(1.0);
            (c.w > 0.0).then(|| egui::pos2(screen.left() + (c.x / c.w * 0.5 + 0.5) * screen.width(), screen.top() + (0.5 - c.y / c.w * 0.5) * screen.height()))
        };
        let at = Vec3::from(h.at);
        let (Some(c), Some(e)) = (to_screen(at), to_screen(at + Vec3::Y * h.r)) else { return };
        let painter = ctx.layer_painter(egui::LayerId::background());
        let ring = Color32::from_rgba_unmultiplied(255, 210, 90, 200);
        painter.circle_stroke(c, (e - c).length().max(6.0), egui::Stroke::new(1.5, ring));
        let label = |id: &'static str| match id {
            "flaps_up" if self.spec.lever.is_some() => t!("game.raise_nose_visor"),
            "flaps_down" if self.spec.lever.is_some() => t!("game.lower_nose_visor"),
            "speedbrake" if self.spec.chute.is_some() => t!("game.drag_chute"),
            _ => bind::ACTIONS.iter().find(|a| a.id == id).map(|a| a.label()).unwrap_or_else(|| aircraft::c172::cabin::action_label(id)),
        };
        if aim.is_some() {
            // The pad: each action with the buttons that do it (none: not on the pad).
            let mut rows: Vec<(String, String)> = Vec::new();
            let mut add = |id: &'static str, extra: &str| rows.push((padmap::spec_of(id), format!("{}{extra}", label(id))));
            if let Some(id) = h.click { add(id, ""); }
            if let Some(id) = h.hold { add(id, &if h.click.is_none() { format!(" ({})", t!("game.hold")) } else { String::new() }); }
            if let Some((up, down)) = h.wheel { add(up, ""); add(down, ""); }
            rows.dedup_by(|a, b| a.0 == b.0 && a.1 == b.1);
            if let Some(st) = h.click.or(h.wheel.map(|w| w.0)).and_then(|id| self.hot_state(id)) {
                rows.push((String::new(), st));
            }
            let p = ctx.layer_painter(egui::LayerId::background());
            let x0 = screen.center().x + 18.0;
            let y0 = screen.center().y + 16.0;
            let gw = rows.iter().map(|r| if r.0.is_empty() { 0.0 } else { padui::spec_width(&p, &r.0, 18.0) + 6.0 }).fold(0.0, f32::max);
            for (k, (spec, text)) in rows.iter().enumerate() {
                let y = y0 + 22.0 * k as f32;
                if !spec.is_empty() {
                    padui::paint_spec(&p, x0, y, spec, 18.0, Color32::WHITE);
                }
                let pos = egui::pos2(x0 + gw, y);
                p.text(pos + egui::vec2(1.0, 1.0), Align2::LEFT_CENTER, text, FontId::proportional(13.5), Color32::from_black_alpha(200));
                p.text(pos, Align2::LEFT_CENTER, text, FontId::proportional(13.5), Color32::WHITE);
            }
            return;
        }
        let mut lines: Vec<String> = Vec::new();
        if let Some(id) = h.click {
            let hold = h.hold.map(|k| t!("game.hold_2", label(k))).unwrap_or_default();
            lines.push(format!("{}{hold}", label(id)));
        }
        if h.click.is_none() {
            if let Some(id) = h.hold { lines.push(format!("{} ({})", label(id), t!("game.hold"))); }
        }
        if let Some((up, down)) = h.wheel {
            lines.push(format!("{} {} / {}", t!("game.wheel"), label(up), label(down)));
        }
        if let Some(s) = h.click.or(h.wheel.map(|w| w.0)).and_then(|id| self.hot_state(id)) {
            lines.push(s);
        }
        let mouse = self.cursor.map(|(x, y)| egui::pos2(x as f32 / ctx.pixels_per_point(), y as f32 / ctx.pixels_per_point())).unwrap_or(c);
        // (On the right of the screen the label goes left of the mouse, so it stays on it.)
        let left = mouse.x > screen.center().x;
        let (align, dx) = if left { (Align2::RIGHT_TOP, -16.0) } else { (Align2::LEFT_TOP, 16.0) };
        for (k, s) in lines.iter().enumerate() {
            let pos = mouse + egui::vec2(dx, 6.0 + 16.0 * k as f32);
            painter.text(pos + egui::vec2(1.0, 1.0), align, s, FontId::proportional(13.5), Color32::from_black_alpha(200));
            painter.text(pos, align, s, FontId::proportional(13.5), Color32::WHITE);
        }
    }

    /// the autopilot page: its modes as keys, then the four settings it flies to.
    pub(crate) fn autopilot_page(&mut self, ui: &mut egui::Ui) {
        use autopilot::{Lat, Vert};
        use egui::Color32;
        use flightui::{big, cells, key, note, tag, wide_tile, GAP, LIT};
        let s = autopilot::State::of(&self.plane);
        let (on, armed) = self.ap.annunciation();
        let mut lat = None;
        let mut vert = None;
        let mut toggle = false;
        let mut at = false;
        wide_tile(ui, |ui| {
            ui.horizontal(|ui| {
                tag(ui, t!("game.modes"));
                ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                    let line = if !self.ap.on {
                        t!("game.off_f5_turns_it_on").to_string()
                    } else if armed.is_empty() {
                        on.join("  ")
                    } else {
                        t!("game.armed_2", on.join("  "), armed.join("  "))
                    };
                    ui.label(egui::RichText::new(line).font(menu::caption()).color(if self.ap.on { LIT } else { flightui::SOFT }));
                });
            });
            ui.add_space(2.0);
            let n = 7.0;
            let w = (ui.available_width() - GAP * (n - 1.0)) / n;
            ui.horizontal(|ui| {
                ui.spacing_mut().item_spacing.x = GAP;
                toggle = key(ui, "AP", self.ap.on, w, 40.0).on_hover_text("F5").clicked();
                for (m, name, k) in [(Lat::Hdg, "HDG", "7"), (Lat::Nav, "NAV", "8"), (Lat::Apr, "APR", "9")] {
                    if key(ui, name, self.ap.on && self.ap.lat == m, w, 40.0).on_hover_text(k).clicked() {
                        lat = Some(m);
                    }
                }
                for (m, name, k) in [(Vert::Alt, "ALT", "0"), (Vert::Vs, "VS", "")] {
                    let r = key(ui, name, self.ap.on && self.ap.vert == m, w, 40.0);
                    if (if k.is_empty() { r } else { r.on_hover_text(k) }).clicked() {
                        vert = Some(m);
                    }
                }
                at = key(ui, "AT", self.ap.at, w, 40.0).on_hover_text(t!("game.autothrottle")).clicked();
            });
        });
        if at {
            self.ap_at_toggle();
        }
        if toggle {
            self.ap_toggle();
        }
        if let Some(m) = lat {
            self.ap_lat(m);
        }
        if let Some(m) = vert {
            self.ap_vert(m);
        }
        // the settings: a big figure, then less, sync to the aircraft's own, more.
        let values = [
            ("HDG", format!("{:03.0}", self.ap.hdg.rem_euclid(360.0)), "°"),
            ("ALT", format!("{:.0}", self.ap.alt * 3.28084), "ft"),
            ("VS", format!("{:+.0}", self.ap.vs * 196.85), "fpm"),
            ("SPD", format!("{:.0}", self.ap.spd * 1.943_84), "kt"),
        ];
        let mut steps = [(false, false, false); 4];
        cells(ui, 4, 112.0, |ui, i| {
            let (name, v, unit) = &values[i];
            tag(ui, name);
            big(ui, v, unit, Color32::WHITE);
            ui.add_space(4.0);
            ui.horizontal(|ui| {
                ui.spacing_mut().item_spacing.x = 4.0;
                let side = 30.0;
                let mid = ui.available_width() - 2.0 * side - 8.0;
                steps[i].0 = hold_repeat(&key(ui, "−", false, side, 28.0));
                steps[i].2 = key(ui, t!("game.sync"), false, mid, 28.0).on_hover_text(t!("game.set_to_what_the_aircraft")).clicked();
                steps[i].1 = hold_repeat(&key(ui, "+", false, side, 28.0));
            });
        });
        let sign = |(m, p, _): (bool, bool, bool)| if p { 1.0 } else if m { -1.0 } else { 0.0 };
        let d = sign(steps[0]);
        if d != 0.0 {
            self.ap.hdg = (self.ap.hdg + 5.0 * d).rem_euclid(360.0);
        }
        if steps[0].2 {
            self.ap.hdg = s.hdg.round();
        }
        let d = sign(steps[1]);
        if d != 0.0 {
            self.ap.alt = (((self.ap.alt * 3.28084 / 100.0).round() * 100.0 + 100.0 * d).max(0.0)) / 3.28084;
        }
        if steps[1].2 {
            self.ap.alt = (s.alt * 3.28084 / 100.0).round() * 100.0 / 3.28084;
        }
        let d = sign(steps[2]);
        if d != 0.0 {
            self.ap_vs_step(d > 0.0);
        }
        if steps[2].2 {
            self.ap.vs = (s.vs * 196.85 / 100.0).round() * 100.0 / 196.85;
        }
        let d = sign(steps[3]);
        if d != 0.0 {
            self.ap_spd_step(d > 0.0);
        }
        if steps[3].2 {
            self.ap.spd = s.ias;
        }
        note(ui, t!("game.nav_and_apr_follow_nav"));
    }

    /// the radio page: the two receivers, the stations near, and the altimeter.
    pub(crate) fn radio_page(&mut self, ui: &mut egui::Ui) {
        use egui::{Color32, RichText};
        use flightui::{big, cells, key, note, pick_row, tag, wide_tile, LIT, SOFT};
        use nav::Kind;
        let pos = self.plane.pos;
        let (la, lo, _) = geo::pos_to_lla(pos);
        let (lat, lon) = (la.to_degrees(), lo.to_degrees());
        let nav = self.radios.nav.clone();
        let adf = self.radios.adf.clone();
        let reading = nav.as_ref().map(|st| nav::nav_reading(st, self.radios.obs, pos));
        let hdg = { let (e, n, _) = geo::enu(pos); let f = self.plane.forward(); f.dot(e).atan2(f.dot(n)).to_degrees() };
        let adf_brg = adf.as_ref().and_then(|st| nav::adf_bearing(st, pos, hdg));
        let mut nav_off = false;
        let mut adf_off = false;
        let mut obs_step = 0.0;
        let mut direct = false;
        cells(ui, 2, 132.0, |ui, i| {
            let off = |ui: &mut egui::Ui| {
                let mut hit = false;
                ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                    hit = key(ui, t!("game.off"), false, 64.0, 22.0).clicked();
                });
                hit
            };
            if i == 0 {
                let mut hit = false;
                ui.horizontal(|ui| {
                    tag(ui, "NAV 1  ·  VOR / ILS");
                    if nav.is_some() {
                        hit = off(ui);
                    }
                });
                nav_off = hit;
                match (&nav, &reading) {
                    (Some(st), Some(r)) => {
                        // an ils without a frequency goes by its runway.
                        let f = st.freq_text();
                        let has_freq = f.starts_with(|c: char| c.is_ascii_digit());
                        if has_freq {
                            big(ui, &f, "MHz", LIT);
                        } else {
                            big(ui, &st.label(), "", LIT);
                        }
                        let mut state = if !r.live {
                            t!("game.no_signal").to_string()
                        } else {
                            match r.to { Some(true) => "TO".into(), Some(false) => "FROM".into(), None => "LOC".to_string() }
                        };
                        if r.live && r.gs.is_some() {
                            state += "  ·  G/S";
                        }
                        if let Some(d) = r.dme.filter(|_| r.live) {
                            state += &format!("  ·  DME {d:.1}");
                        }
                        note(ui, &if has_freq { format!("{}  ·  {state}", st.label()) } else { format!("{f}  ·  {state}") });
                        ui.add_space(2.0);
                        if st.kind == Kind::Ils {
                            note(ui, &t!("game.course_03_0_2", st.course));
                        } else {
                            ui.horizontal(|ui| {
                                ui.spacing_mut().item_spacing.x = 4.0;
                                for (txt, d) in [("−10", -10.0), ("−1", -1.0)] {
                                    if key(ui, txt, false, 36.0, 24.0).clicked() {
                                        obs_step = d;
                                    }
                                }
                                ui.label(RichText::new(format!("OBS {:03.0}°", self.radios.obs)).font(menu::semibold(14.0)).color(Color32::WHITE));
                                for (txt, d) in [("+1", 1.0), ("+10", 10.0)] {
                                    if key(ui, txt, false, 36.0, 24.0).clicked() {
                                        obs_step = d;
                                    }
                                }
                                direct = key(ui, t!("game.direct"), false, ui.available_width(), 24.0).clicked();
                            });
                        }
                    }
                    _ => {
                        big(ui, "---.--", "MHz", SOFT);
                        note(ui, t!("game.pick_a_station_below"));
                    }
                }
            } else {
                let mut hit = false;
                ui.horizontal(|ui| {
                    tag(ui, "ADF  ·  NDB");
                    if adf.is_some() {
                        hit = off(ui);
                    }
                });
                adf_off = hit;
                match &adf {
                    Some(st) => {
                        big(ui, &st.freq_text(), "kHz", LIT);
                        note(ui, &st.label());
                        match adf_brg {
                            Some(b) => note(ui, &t!("game.needle_03_0_relative", b.rem_euclid(360.0))),
                            None => note(ui, t!("game.no_signal")),
                        }
                    }
                    None => {
                        big(ui, "---", "kHz", SOFT);
                        note(ui, t!("game.pick_a_beacon_below"));
                    }
                }
            }
        });
        if nav_off {
            self.radios.nav = None;
        }
        if adf_off {
            self.radios.adf = None;
        }
        if let Some(st) = &nav {
            if obs_step != 0.0 {
                self.radios.obs = (self.radios.obs.round() + obs_step).rem_euclid(360.0);
            }
            if direct {
                self.radios.obs = nav::bearing(pos, st.pos()).round();
            }
        }
        // the stations near, a row to tune each.
        let mut vors = nav::near(lat, lon, 200_000.0, Kind::Vor);
        vors.truncate(8);
        let mut ils = nav::near(lat, lon, 40_000.0, Kind::Ils);
        ils.truncate(8);
        vors.extend(ils);
        vors.sort_by(|a, b| a.1.total_cmp(&b.1));
        vors.truncate(7);
        let mut ndbs = nav::near(lat, lon, 150_000.0, Kind::Ndb);
        ndbs.truncate(7);
        let rows = vors.len().max(ndbs.len()).max(1) as f32;
        let mut tune_nav = None;
        let mut tune_adf = None;
        cells(ui, 2, 30.0 + rows * 32.0, |ui, i| {
            ui.spacing_mut().item_spacing.y = 2.0;
            let (list, now, empty) = if i == 0 { (&vors, &self.radios.nav, t!("game.no_vor_or_ils_in")) } else { (&ndbs, &self.radios.adf, t!("game.no_beacon_in_range")) };
            tag(ui, if i == 0 { t!("game.stations_near") } else { t!("game.beacons_near") });
            if list.is_empty() {
                note(ui, empty);
            }
            for (st, d) in list {
                let on = now.as_ref() == Some(st);
                if pick_row(ui, &st.freq_text(), &st.label(), &format!("{:.0} km", d / 1000.0), on).clicked() && !on {
                    if i == 0 { tune_nav = Some(st.clone()) } else { tune_adf = Some(st.clone()) }
                }
            }
        });
        if let Some(st) = tune_nav {
            self.radios.tune_nav(st, pos);
        }
        if let Some(st) = tune_adf {
            self.radios.tune_adf(st);
        }
        // the altimeter: its setting large, the keys to change it at the right.
        let qnh = self.wx.qnh;
        let set = self.radios.setting(qnh);
        let src = if self.wx.live && !self.wx.live_station.is_empty() { self.wx.live_station.clone() } else { t!("game.standard").into() };
        let mut baro = self.radios.baro;
        wide_tile(ui, |ui| {
            ui.horizontal(|ui| {
                ui.vertical(|ui| {
                    ui.spacing_mut().item_spacing.y = 2.0;
                    tag(ui, t!("game.altimeter"));
                    big(ui, &format!("{set:.0}"), "hPa", Color32::WHITE);
                    note(ui, &format!("QNH {qnh:.0} hPa  ·  {src}"));
                });
                ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                    ui.spacing_mut().item_spacing.x = 4.0;
                    if key(ui, "STD", baro == Some(1013.25), 56.0, 32.0).on_hover_text("1013 hPa").clicked() {
                        baro = Some(1013.25);
                    }
                    if key(ui, "QNH", baro.is_none(), 56.0, 32.0).on_hover_text("X").clicked() {
                        baro = None;
                    }
                    if key(ui, "+1", false, 44.0, 32.0).clicked() {
                        baro = Some(set.round() + 1.0);
                    }
                    if key(ui, "−1", false, 44.0, 32.0).clicked() {
                        baro = Some(set.round() - 1.0);
                    }
                });
            });
        });
        self.radios.baro = baro;
    }

    /// The cockpit warnings: stall, terrain ahead, nose dive, too low, sink
    /// rate, overspeed and gear up.
    pub(crate) fn warnings(&mut self) -> audio::Warn {
        let p = &self.plane;
        let mut w = audio::Warn::default();
        // (Nobody is aboard a rocket to be warned.)
        if self.crashed || self.mode == Mode::Menu || p.on_ground || p.spec.rocket().is_some() {
            return w;
        }
        let up = p.pos.normalize();
        let (la, lo, h) = geo::pos_to_lla(p.pos);
        let Some(g) = self.world.ground(la, lo) else { return w };
        let agl = h - g.h;
        if agl < 3.0 {
            return w;
        }
        let vs = p.vel.dot(up);
        let air = p.ias();
        let pitch = p.forward().dot(up).clamp(-1.0, 1.0).asin().to_degrees();
        if air > 8.0 {
            let sa = p.stall_alpha();
            w.stall = smoothstep(sa - 0.07, sa - 0.01, p.alpha.abs()) as f32;
        }
        let over = p.overspeed();
        if over > 0.0 {
            w.overspeed = (over / 13.0).clamp(0.1, 1.0) as f32;
        }
        // Going down nose first, steeply and fast.
        if vs < -10.0 {
            w.dive = smoothstep(-20.0, -55.0, pitch) as f32;
            if pitch < -22.0 || vs < -40.0 {
                w.dive = w.dive.max(0.2);
            }
        }
        // What is along the flight path in the next few seconds: ground, and
        // any building standing on it.
        let (mut tti, mut tower) = (f64::INFINITY, false);
        if p.vel.length() > 15.0 && agl < 1500.0 {
            for t in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0, 12.0] {
                let (la, lo, h) = geo::pos_to_lla(p.pos + p.vel * t);
                let Some(g) = self.world.ground(la, lo) else { continue };
                let b = if h - g.h < 400.0 { self.world.building(la, lo).filter(|b| !b.bridge && h < b.top + 3.0 && h > b.base - 3.0) } else { None };
                if b.is_some() || h < g.h + 3.0 {
                    (tti, tower) = (t, b.is_some());
                    break;
                }
            }
        }
        // A gentle descent with the gear down is a landing, not a warning
        // (unless it is into a building).
        let landing = p.gear >= 1.0 && vs > -5.0 && !tower;
        let closing = if vs < -1.0 { agl / -vs } else { f64::INFINITY };
        let now = self.real;
        let trip = [
            !landing && (tti <= 5.0 || closing < 5.0),
            !landing && (tti <= 10.0 || (agl < 46.0 && vs < -1.5 && p.gear < 1.0)),
            !landing && agl < 600.0 && vs < -12.0,
            p.sys.powered() && p.gear < 1.0 && (agl < 150.0 && p.throttle < 0.35 || p.spec.id == 0 && p.flap_deg() > 20.0),
        ];
        for (t, on) in self.warn_t.iter_mut().zip(trip) {
            if on {
                *t = now;
            }
        }
        let held = |i: usize| now - self.warn_t[i] < 0.6;
        (w.pull_up, w.too_low, w.sink, w.gear) = (held(0), held(1), held(2), held(3));
        w
    }

    /// The start screen drawn over the globe: labels, the chosen spot, and the panel.
    pub(crate) fn menu_ui(&mut self, vp: Mat4, cam: DVec3, w: f32, h: f32) -> (Vec<egui::ClippedPrimitive>, egui::TexturesDelta, f32) {
        let raw = self.egui_input();
        let mut go: Option<String> = None;
        let mut start = false;
        let mut jump: Option<(f64, f64, &'static str)> = None;
        let mut airport: Option<u32> = None;
        let alt = self.menu.alt;
        self.src.google.update_attribution(self.menu.lat, self.menu.lon, alt);
        let out = self.egui_ctx.clone().run_ui(raw, |root| {
            let ctx = &root.ctx().clone();
            self.pad_pass(ctx);
            // The main menu, the aircraft and the settings screens each take
            // the whole window; the rest of this draws the globe's.
            match self.menu.screen {
                menu::Screen::Main => {
                    self.main_menu(ctx);
                    padui::focus_ring(ctx, menu::ACCENT);
                    return;
                }
                menu::Screen::Settings => {
                    if settings_ui::show(ctx, self, false) {
                        self.menu.screen = self.menu.set_back;
                        self.pad_home = true;
                    }
                    padui::focus_ring(ctx, menu::ACCENT);
                    return;
                }
                menu::Screen::Aircraft => {
                    self.aircraft_screen(ctx);
                    padui::focus_ring(ctx, menu::ACCENT);
                    return;
                }
                menu::Screen::Fly => {}
            }
            use egui::{Align2, Color32, FontId, RichText};
            let ppp = ctx.pixels_per_point();
            // With a gamepad, X starts at the crosshair in the middle of the screen.
            let aim = padui::active().then(|| egui::pos2(w * 0.5 / ppp, h * 0.5 / ppp));
            // Screen position of a place, if it is on the near side of the planet.
            let project = |lat: f64, lon: f64| -> Option<egui::Pos2> {
                let p = geo::lla_to_pos(lat.to_radians(), lon.to_radians(), 0.0);
                if p.normalize().dot((cam - p).normalize()) < 0.05 {
                    return None;
                }
                let c = vp * (p - cam).as_vec3().extend(1.0);
                if c.w <= 0.0 {
                    return None;
                }
                let (x, y) = ((c.x / c.w * 0.5 + 0.5) * w, (0.5 - c.y / c.w * 0.5) * h);
                (x > -50.0 && y > -50.0 && x < w + 50.0 && y < h + 50.0).then(|| egui::pos2(x / ppp, y / ppp))
            };
            let painter = ctx.layer_painter(egui::LayerId::background());
            let label = |p: egui::Pos2, text: &str, size: f32, col: Color32| {
                painter.text(p + egui::vec2(1.0, 1.0), Align2::LEFT_CENTER, text, menu::medium(size), Color32::from_black_alpha(200));
                painter.text(p, Align2::LEFT_CENTER, text, menu::medium(size), col);
            };
            // (where the other players are on screen: city names give way to theirs)
            let mp_at: Vec<egui::Pos2> = self.mp_world.iter().filter_map(|sp| project(sp.lat_deg(), sp.lon_deg())).collect();
            if alt > 25_000.0 {
                // cities next to the start marker give way to its label.
                let pick_at = self.menu.pick.and_then(|(la, lo)| project(la, lo));
                for (name, lat, lon, tier) in menu::CITIES {
                    if (*tier > 1 && alt > 7.0e6) || (*tier > 2 && alt > 1.2e6) {
                        continue;
                    }
                    let clear = |p: &egui::Pos2| pick_at.is_none_or(|k| (*p - k).length() > 70.0) && mp_at.iter().all(|m| (m.y - p.y).abs() > 16.0 || (m.x - p.x).abs() > 90.0);
                    if let Some(p) = project(*lat, *lon).filter(clear) {
                        painter.circle_filled(p, 2.5, Color32::from_rgba_unmultiplied(255, 255, 255, 220));
                        label(p + egui::vec2(7.0, 0.0), tr_en(name), if *tier == 1 { 14.0 } else { 12.5 }, Color32::from_rgba_unmultiplied(255, 255, 255, 225));
                    }
                }
            }
            // Airports, once zoomed in far enough to tell them apart. Each one can be clicked.
            self.menu.markers.clear();
            if alt < 450_000.0 {
                let db = airports::Db::get();
                let mut n = 0;
                for (i, _) in db.near(self.menu.lat, self.menu.lon, (alt * 1.6).min(600_000.0)) {
                    let a = &db.apts[i as usize];
                    if a.kind < 1 && alt > 60_000.0 || a.kind < 2 && alt > 200_000.0 || !a.any_paved() || n >= 80 {
                        continue;
                    }
                    if let Some(p) = project(a.lat, a.lon) {
                        n += 1;
                        self.menu.markers.push((i, p.x * ppp, p.y * ppp));
                        let chosen = self.menu.airport == Some(i);
                        let hover = ctx.pointer_hover_pos().is_some_and(|h| (h - p).length() < 14.0 / ppp) || aim.is_some_and(|c| (c - p).length() < 28.0);
                        let col = if chosen || hover { menu::ACCENT } else if a.kind == 2 { Color32::from_rgb(120, 200, 255) } else { Color32::from_rgb(170, 200, 220) };
                        if hover {
                            painter.circle_stroke(p, 8.0, egui::Stroke::new(1.5, col));
                            label(p + egui::vec2(if chosen { 18.0 } else { 6.0 }, 16.0), &a.name.chars().take(40).collect::<String>(), 13.0, col);
                        }
                        painter.rect_filled(egui::Rect::from_center_size(p, egui::vec2(5.0, 5.0)), 1.0, col);
                        // the chosen airport is named by the start marker.
                        if !chosen {
                            label(p + egui::vec2(6.0, 0.0), &a.ident, if a.kind == 2 { 13.0 } else { 12.0 }, col);
                        }
                    }
                }
            }
            // The other players (multiplayer, connected): an arrow each, the
            // way they fly, with their name; more about them under the mouse.
            if mp::ENABLED && !self.mp_world.is_empty() {
                let col = MP_COLOUR;
                let shade = Color32::from_black_alpha(170);
                let d = (alt / 111_000.0 * 0.03).clamp(0.002, 0.6);
                let crowd = self.mp_world.len() > 24 && alt > 3.0e6;
                // (a name that would overlap one already written is left to the mouse)
                let mut named: Vec<egui::Rect> = Vec::new();
                for sp in &self.mp_world {
                    let (la, lo) = (sp.lat_deg(), sp.lon_deg());
                    let Some(p) = project(la, lo) else { continue };
                    let h = sp.heading_deg().to_radians();
                    let ahead = project(la + d * h.cos(), lo + d * h.sin() / la.to_radians().cos().max(0.05));
                    let dir = ahead.map(|a| a - p).filter(|v| v.length() > 0.05).map(|v| v.normalized()).unwrap_or(egui::vec2(0.0, -1.0));
                    let side = egui::vec2(-dir.y, dir.x);
                    let arrow = |k: f32| vec![p + dir * 8.0 * k, p - dir * 5.0 * k + side * 5.5 * k, p - dir * 2.0 * k, p - dir * 5.0 * k - side * 5.5 * k];
                    let hover = ctx.pointer_hover_pos().is_some_and(|m| (m - p).length() < 12.0) || aim.is_some_and(|c| (c - p).length() < 20.0);
                    let k = if hover { 1.35 } else { 1.0 };
                    painter.add(egui::Shape::closed_line(arrow(k), egui::Stroke::new(3.0, shade)));
                    // (two triangles: the arrowhead's notch makes it concave)
                    let a = arrow(k);
                    painter.add(egui::Shape::convex_polygon(vec![a[0], a[1], a[2]], col, egui::Stroke::NONE));
                    painter.add(egui::Shape::convex_polygon(vec![a[0], a[2], a[3]], col, egui::Stroke::NONE));
                    let at = p + egui::vec2(11.0, 0.0);
                    let room = egui::Rect::from_min_size(at - egui::vec2(0.0, 9.0), egui::vec2(9.0 * sp.name.chars().count() as f32 + 8.0, 18.0));
                    if hover || (!crowd && named.iter().all(|r| !r.intersects(room))) {
                        label(at, &sp.name, 13.0, col);
                        named.push(room);
                    }
                    if hover {
                        let ac = mp_proto::AIRCRAFT.get(sp.aircraft as usize).copied().unwrap_or("?");
                        let how = if sp.flags & mp_proto::F_GROUND != 0 { t!("game.on_the_ground").to_string() } else { format!("{:.0} ft  ·  {} kt  ·  {:03.0}°", sp.alt_m() * 3.28084, sp.speed, sp.heading_deg()) };
                        label(p + egui::vec2(11.0, 15.0), &format!("{ac}  ·  {how}"), 11.5, Color32::from_rgba_unmultiplied(255, 255, 255, 220));
                    }
                }
            }
            if let Some((lat, lon)) = self.menu.pick {
                if let Some(p) = project(lat, lon) {
                    let accent = menu::ACCENT;
                    let pulse = 11.0 + 3.0 * (self.real * 3.0).sin() as f32;
                    painter.circle_stroke(p, pulse, egui::Stroke::new(2.0, accent));
                    painter.circle_filled(p, 3.5, accent);
                    let name = self.menu.airport.map(|i| airports::Db::get().apts[i as usize].ident.clone());
                    label(p + egui::vec2(18.0, 0.0), &name.unwrap_or_else(|| t!("game.start_here").to_string()), 16.0, accent);
                }
            }
            if let Some(c) = aim {
                let st = egui::Stroke::new(1.5, Color32::from_white_alpha(200));
                let sh = egui::Stroke::new(3.0, Color32::from_black_alpha(110));
                for s in [sh, st] {
                    painter.circle_stroke(c, 9.0, s);
                    for d in [egui::vec2(1.0, 0.0), egui::vec2(-1.0, 0.0), egui::vec2(0.0, 1.0), egui::vec2(0.0, -1.0)] {
                        painter.line_segment([c + d * 13.0, c + d * 20.0], s);
                    }
                }
            }
            use menu::{ACCENT, DIM, TEXT};
            const W: f32 = 340.0;
            const M: f32 = 22.0;
            let screen = ctx.content_rect();
            // Top left: back to the main menu, then the aircraft card (hangar_ui.rs).
            let mut back = false;
            egui::Area::new(egui::Id::unique("menu_back")).fixed_pos(egui::pos2(M, M)).show(ctx, |ui| {
                let (r, resp) = ui.allocate_exact_size(egui::vec2(132.0, 34.0), egui::Sense::click());
                resp.widget_info(|| egui::WidgetInfo::labeled(egui::Role::Button, true, t!("game.menu")));
                let lit = menu::ease(ctx, resp.id, resp.hovered() || resp.has_focus());
                let p = ui.painter();
                p.rect_filled(r, menu::R_WIDGET, menu::mix(menu::PANEL, Color32::from_rgba_premultiplied(40, 47, 58, 238), lit));
                p.rect_stroke(r, menu::R_WIDGET, egui::Stroke::new(1.0, menu::mix(menu::LINE_HI, Color32::from_white_alpha(70), lit)), egui::StrokeKind::Inside);
                menu::chevron(p, r.left_center() + egui::vec2(16.0 - 3.0 * lit, 0.0), 5.5, 2.0, menu::mix(TEXT, ACCENT, lit));
                p.text(r.left_center() + egui::vec2(30.0, 0.0), Align2::LEFT_CENTER, t!("game.menu"), menu::label(), menu::mix(TEXT, Color32::WHITE, lit));
                match Hint::of("Esc", "B") {
                    Hint::Text(h) => {
                        p.text(r.right_center() - egui::vec2(12.0, 0.0), Align2::RIGHT_CENTER, h, FontId::monospace(11.0), DIM);
                    }
                    Hint::Pad(spec) => {
                        let x = r.right() - 10.0 - padui::spec_width(p, spec, 18.0);
                        padui::paint_spec(p, x, r.center().y, spec, 18.0, DIM);
                    }
                    Hint::None => {}
                }
                if resp.clicked() {
                    back = true;
                }
                if self.menu.pick.is_none() {
                    self.pad_home_focus(&resp);
                }
            });
            if back {
                self.menu_back();
            }
            // Top middle, while multiplayer is on: how many fly (they are on
            // the globe), or how the connection stands; it opens its settings.
            if mp::ENABLED && self.mp_on {
                let (col, line) = self.mp_line();
                let (title, sub) = match self.mp_flying() {
                    Some(n) => (n, line),
                    None => (line, String::new()),
                };
                let mut open = false;
                egui::Area::new(egui::Id::unique("menu_mp")).anchor(Align2::CENTER_TOP, [0.0, M]).show(ctx, |ui| {
                    let tg = ui.painter().layout_no_wrap(title.clone(), menu::label(), TEXT);
                    let sg = ui.painter().layout_no_wrap(sub.clone(), menu::caption(), DIM);
                    let w = (tg.size().x.max(sg.size().x) + 52.0).clamp(160.0, (screen.width() - 2.0 * (W + 2.0 * M)).max(160.0));
                    let h = if sub.is_empty() { 34.0 } else { 46.0 };
                    let (r, resp) = ui.allocate_exact_size(egui::vec2(w, h), egui::Sense::click());
                    resp.widget_info(|| egui::WidgetInfo::labeled(egui::Role::Button, true, t!("game.multiplayer")));
                    let lit = menu::ease(ctx, resp.id, resp.hovered() || resp.has_focus());
                    let p = ui.painter().with_clip_rect(r);
                    p.rect_filled(r, menu::R_WIDGET, menu::mix(menu::PANEL, Color32::from_rgba_premultiplied(40, 47, 58, 238), lit));
                    p.rect_stroke(r, menu::R_WIDGET, egui::Stroke::new(1.0, menu::mix(menu::LINE_HI, Color32::from_white_alpha(70), lit)), egui::StrokeKind::Inside);
                    p.circle_filled(egui::pos2(r.left() + 18.0, r.center().y), 4.0, col);
                    if sub.is_empty() {
                        p.galley(egui::pos2(r.left() + 32.0, r.center().y - tg.size().y * 0.5), tg, menu::mix(TEXT, Color32::WHITE, lit));
                    } else {
                        p.galley(egui::pos2(r.left() + 32.0, r.top() + 6.0), tg, menu::mix(TEXT, Color32::WHITE, lit));
                        p.galley(egui::pos2(r.left() + 32.0, r.bottom() - 6.0 - sg.size().y), sg, DIM);
                    }
                    if resp.clicked() {
                        open = true;
                    }
                });
                if open {
                    self.open_settings(settings_ui::Section::Multiplayer, menu::Screen::Fly);
                }
            }
            // Below Back: where to spawn on the map.
            let top = M + 34.0 + 12.0;
            // room for the pinned start point and spawn button, as last frame.
            let foot_h = ctx.data(|d| d.get_temp::<f32>(egui::Id::unique("globe_pinned_h"))).unwrap_or(130.0);
            let body_h = (screen.bottom() - M - top - 40.0 - 28.0 - foot_h).max(48.0);
            egui::Area::new(egui::Id::unique("menu")).anchor(Align2::LEFT_TOP, [M, top]).show(ctx, |ui| {
                ui.set_max_height(screen.bottom() - M - top);
                menu::panel().inner_margin(egui::Margin::symmetric(16, 14)).show(ui, |ui| {
                    ui.set_width(W - 32.0);
                    menu::window_title(ui, t!("game.start_location"));
                    egui::ScrollArea::vertical().max_height(body_h).auto_shrink([false, true]).show(ui, |ui| {
                        ui.set_width(ui.available_width());
                        let summary = if self.menu.search.trim().is_empty() { String::new() } else { self.menu.search.chars().take(18).collect() };
                        menu::section(ui, "search", t!("game.search"), &summary, true, |ui| {
                            ui.horizontal(|ui| {
                                let resp = ui.add(egui::TextEdit::singleline(&mut self.menu.search).desired_width(ui.available_width() - 56.0).hint_text(t!("game.city_address_or_airport_sfo")).margin(egui::vec2(8.0, 6.0)));
                                let enter = resp.lost_focus() && ui.input(|i| i.key_pressed(egui::Key::Enter));
                                if (ui.add(egui::Button::new(RichText::new(t!("game.go")).font(menu::body())).min_size(egui::vec2(48.0, 28.0))).clicked() || enter) && !self.menu.search.trim().is_empty() {
                                    go = Some(self.menu.search.trim().to_string());
                                }
                            });
                            ui.add_space(2.0);
                            let tip = if padui::active() { t!("game.or_turn_the_globe_left") } else { t!("game.or_drag_the_globe_scroll") };
                            ui.label(RichText::new(tip).font(menu::caption()).color(DIM));
                        });
                        let place = menu::QUICK.iter().find(|q| self.menu.pick == Some((q.1, q.2))).map(|q| tr_en(q.0)).unwrap_or("");
                        menu::section(ui, "places", t!("game.places"), place, false, |ui| {
                            ui.horizontal_wrapped(|ui| {
                                ui.spacing_mut().item_spacing = egui::vec2(5.0, 5.0);
                                for (name, lat, lon) in menu::QUICK {
                                    let sel = self.menu.pick == Some((*lat, *lon));
                                    if ui.add(egui::Button::new(RichText::new(tr_en(name)).font(menu::caption())).selected(sel)).clicked() {
                                        jump = Some((*lat, *lon, name));
                                    }
                                }
                            });
                        });
                        padui::follow_focus(ui);
                    });
                    // pinned under the list: the start point, a summary and spawn.
                    let pin_top = ui.cursor().top();
                    ui.add_space(12.0);
                    menu::heading(ui, t!("game.start_point"));
                    ui.add_space(2.0);
                    match self.menu.pick {
                        Some((lat, lon)) => {
                            let name = if self.menu.pick_name.is_empty() { t!("game.unnamed_spot").to_string() } else { self.menu.pick_name.chars().take(90).collect() };
                            ui.add(egui::Label::new(RichText::new(name).font(menu::item_title()).color(Color32::WHITE)).wrap());
                            ui.label(RichText::new(t!("game.local", menu::latlon(lat, lon), menu::hhmm(self.menu.hour))).font(menu::caption()).color(DIM));
                        }
                        None => {
                            ui.label(RichText::new(t!("game.pick_a_place_or_click")).font(menu::body()).color(DIM));
                        }
                    }
                    ui.add_space(14.0);
                    ui.painter().hline(ui.max_rect().x_range(), ui.cursor().top() - 7.0, egui::Stroke::new(1.0, menu::LINE));
                    if self.menu.pick.is_some() {
                        let wx = if self.wx.live { t!("game.real_weather").to_string() } else { self.wx.summary().to_lowercase() };
                        let line = format!("{}  ·  {wx}", menu::hhmm(self.menu.hour));
                        ui.add(egui::Label::new(RichText::new(line).font(menu::caption()).color(TEXT)).wrap());
                        ui.add_space(8.0);
                    }
                    let text = if self.menu.starting { t!("game.preparing_2") } else { t!("game.take_off") };
                    let ready = self.menu.pick.is_some() && !self.menu.starting;
                    let take_off = menu::wide_button(ui, text, if ready { Hint::of("Enter", "Menu") } else { Hint::None }, true, ready);
                    if take_off.clicked() {
                        start = true;
                    }
                    if ready {
                        self.pad_home_focus(&take_off);
                    }
                    ctx.data_mut(|d| d.insert_temp(egui::Id::unique("globe_pinned_h"), ui.cursor().top() - pin_top));
                });
            });

            // On the right: the weather and the time.
            let right_h = (screen.height() - M - 64.0 - 28.0).max(200.0);
            egui::Area::new(egui::Id::unique("menu_setup")).anchor(Align2::RIGHT_TOP, [-M, M]).show(ctx, |ui| {
                // (an area lays out in last frame's size: let it grow as sections open)
                ui.set_max_height(right_h);
                menu::panel().inner_margin(egui::Margin::symmetric(16, 14)).show(ui, |ui| {
                    ui.set_width(320.0);
                    menu::window_title(ui, t!("game.conditions"));
                    egui::ScrollArea::vertical().max_height(right_h - 40.0).auto_shrink([false, true]).show(ui, |ui| {
                        ui.set_width(ui.available_width());
                        ui.spacing_mut().slider_width = 116.0;
                        let wx = self.wx.summary();
                        menu::section(ui, "weather", t!("game.weather"), &wx, true, |ui| {
                            self.wx.start_weather(ui);
                        });
                        let when = format!("{} · {}", menu::hhmm(self.menu.hour), weather::date_label(self.doy));
                        menu::section(ui, "time", t!("game.time"), &when, false, |ui| {
                            weather::Weather::start_time(ui, &mut self.menu.hour, &mut self.doy, &mut self.wx.real_time);
                        });
                        padui::follow_focus(ui);
                    });
                });
            });
            self.credits(ctx);
            padui::focus_ring(ctx, ACCENT);
        });
        self.egui_state.handle_platform_output(&self.window, out.platform_output);
        if self.mouse_captured { self.window.set_cursor_visible(false); }
        if let Some((lat, lon, name)) = jump {
            self.menu.look_at(lat, lon, 30_000.0);
            self.menu.pick = Some((lat, lon));
            self.menu.pick_name = tr_en(name).to_string();
            self.menu.airport = None;
            self.menu.runway = None;
        }
        if let Some(i) = airport {
            self.choose_airport(i);
        }
        let want = aircraft::nth(self.menu.aircraft);
        if !std::ptr::eq(want, self.spec) {
            self.want_aircraft(want);
        }
        if let Some(i) = go.as_deref().and_then(|q| airports::Db::get().find(q)) {
            self.choose_airport(i);
            go = None;
        }
        if let Some(q) = go {
            self.menu.pick_name = t!("game.searching_for", q);
            let (tx, rx) = std::sync::mpsc::channel();
            let src = self.src.clone();
            std::thread::spawn(move || {
                let _ = tx.send(geocode(&src.fetch, &q).map(|(la, lo, name)| (la, lo, 0.0, name)));
            });
            self.goto_rx = Some(rx);
        }
        if start {
            self.begin();
        }
        let jobs = self.egui_ctx.tessellate(out.shapes, out.pixels_per_point);
        (jobs, out.textures_delta, out.pixels_per_point)
    }

    /// The ground HUD: the player's health, and in a car its speed and gear,
    /// the camera, and what E would do. Flight instruments stay out of the way
    /// on the ground, and the minimap has the lower left.
    pub(crate) fn ground_hud(&mut self, ctx: &egui::Context) {
        use egui::{Align2, Color32, RichText};
        self.arms_hud(ctx);
        self.law_hud(ctx);
        let (fill, value) = health_bar(self.character.health);
        egui::Area::new(egui::Id::unique("ground hud")).anchor(Align2::RIGHT_BOTTOM, [-24.0, -40.0]).interactable(false).show(ctx, |ui| {
            self.arms_panel(ui);
            egui::Frame::new().fill(Color32::from_black_alpha(150)).corner_radius(menu::R_WIDGET).inner_margin(egui::Margin::symmetric(12, 8)).show(ui, |ui| {
                ui.set_width(240.0);
                ui.horizontal(|ui| {
                    ui.label(RichText::new(t!("ground.health")).font(menu::caption()).color(menu::DIM));
                    ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                        ui.label(RichText::new(value).font(menu::semibold(13.0)).color(if fill < 0.3 { menu::BAD } else { Color32::WHITE }));
                    });
                });
                let (r, _) = ui.allocate_exact_size(egui::vec2(216.0, 8.0), egui::Sense::hover());
                let p = ui.painter();
                p.rect_filled(r, 3.0, Color32::from_gray(50));
                let mut bar = r;
                bar.set_width(r.width() * fill);
                p.rect_filled(bar, 3.0, if fill < 0.3 { menu::BAD } else { menu::ACCENT });
                ui.add_space(3.0);
                let view = if self.mode == Mode::Drive {
                    if self.ground_first_person { t!("ground.hood_view") } else { t!("ground.chase_view") }
                } else if self.ground_first_person {
                    t!("ground.first_person")
                } else {
                    t!("ground.third_person")
                };
                ui.label(RichText::new(view).font(menu::caption()).color(menu::DIM));
            });
        });
        if self.mode == Mode::Fall {
            let c = &self.character;
            let (lat, lon, alt) = geo::pos_to_lla(c.pos);
            let agl = self.world.ground(lat, lon).map_or(alt, |g| alt - g.h);
            let up = c.pos.normalize();
            let (east, north, _) = geo::enu(c.pos);
            let down = -c.vel.dot(up);
            let wind_dir = (c.wind.dot(east).atan2(c.wind.dot(north)).to_degrees() + 180.0).rem_euclid(360.0);
            let wind_speed = c.wind.length();
            let fall = c.fall.as_ref();
            let freefall = fall.is_some_and(|f| f.phase == bailout::Phase::Freefall);
            let (title, hint, colour) = match fall {
                Some(f) if f.phase == bailout::Phase::Freefall => {
                    let low = agl < 400.0;
                    let title = if f.exit == bailout::Exit::Eject { t!("fall.title_ejected") } else { t!("fall.title_freefall") };
                    (title, t!("fall.track_hint"), if low { menu::BAD } else { Color32::WHITE })
                }
                Some(f) if f.open < 0.98 => (t!("fall.title_opening"), t!("fall.steer_hint"), menu::ACCENT),
                _ => (t!("fall.title_canopy"), t!("fall.steer_hint"), menu::ACCENT),
            };
            egui::Area::new(egui::Id::unique("fall hud")).anchor(Align2::RIGHT_BOTTOM, [-24.0, -132.0]).interactable(false).show(ctx, |ui| {
                egui::Frame::new().fill(Color32::from_black_alpha(160)).corner_radius(menu::R_WIDGET).inner_margin(egui::Margin::symmetric(12, 8)).show(ui, |ui| {
                    ui.set_width(240.0);
                    ui.horizontal(|ui| {
                        ui.label(RichText::new(title).font(menu::caption()).color(colour));
                        ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                            if fall.is_some_and(|f| f.phase == bailout::Phase::Freefall && agl < 400.0) {
                                ui.label(RichText::new(t!("fall.low")).font(menu::bold(15.0)).color(menu::BAD).extra_letter_spacing(1.0));
                            }
                        });
                    });
                    ui.add_space(3.0);
                    let row = |ui: &mut egui::Ui, what: &str, what_value: String| {
                        ui.horizontal(|ui| {
                            ui.label(RichText::new(what).font(menu::caption()).color(menu::DIM));
                            ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                                ui.label(RichText::new(what_value).font(menu::semibold(13.0)).color(Color32::WHITE));
                            });
                        });
                    };
                    row(ui, t!("fall.altitude"), format!("{agl:.0} m"));
                    row(ui, t!("fall.descent"), format!("{down:.1} m/s"));
                    row(ui, t!("fall.wind"), format!("{wind_dir:03.0}°  {wind_speed:.0} m/s"));
                    if let Some(f) = fall.filter(|f| f.phase == bailout::Phase::Canopy && f.open < 0.98) {
                        row(ui, t!("fall.title_opening"), format!("{:.0} %", f.open * 100.0));
                    }
                    ui.add_space(3.0);
                    ui.label(RichText::new(hint).font(menu::caption()).color(menu::DIM));
                    if fall.is_some_and(|f| f.phase == bailout::Phase::Canopy) {
                        ui.label(RichText::new(t!("fall.speed_hint")).font(menu::caption()).color(menu::DIM));
                    }
                });
            });
            if freefall {
                // The parachute button: a mouse click does what the jump key
                // and the pad's A do. The area is interactive so the button is
                // not just a label, and clicking it never starts a look drag.
                let key_label = bind::action_in(bind::Context::Foot, "jump")
                    .and_then(|a| self.binds.key_of(bind::Context::Foot, a))
                    .map(bind::key_name)
                    .unwrap_or_else(|| "Space".to_string());
                let pad_label = padmap::FOOT_LAYOUT.iter().find(|(id, _)| *id == "jump").map(|(_, c)| c.spec()).unwrap_or_else(|| "A".to_string());
                let label = format!("{}   {}", if padui::active() { pad_label } else { key_label }, t!("fall.open_button"));
                let mut pull = false;
                egui::Area::new(egui::Id::unique("fall pull")).anchor(Align2::CENTER_BOTTOM, [0.0, -110.0]).interactable(true).show(ctx, |ui| {
                    egui::Frame::new().fill(Color32::from_black_alpha(140)).corner_radius(menu::R_WIDGET).inner_margin(egui::Margin::symmetric(8, 6)).show(ui, |ui| {
                        let b = ui.add(egui::Button::new(RichText::new(label).font(menu::bold(15.0)).color(menu::ON_ACCENT)).fill(menu::ACCENT).corner_radius(menu::R_WIDGET).min_size(egui::vec2(270.0, 40.0))).on_hover_cursor(egui::CursorIcon::PointingHand);
                        pull = b.clicked();
                    });
                });
                if pull {
                    // The same input the key and the pad feed: the next fall
                    // step pulls the ripcord and reports it.
                    self.pad_jump = true;
                }
            }
        }
        if self.mode == Mode::Drive {
            let (speed, gear) = self.vehicle.as_ref().map_or((0.0, 1), |v| (v.speed(), v.gear));
            egui::Area::new(egui::Id::unique("car hud")).anchor(Align2::RIGHT_BOTTOM, [-24.0, -132.0]).interactable(false).show(ctx, |ui| {
                egui::Frame::new().fill(Color32::from_black_alpha(150)).corner_radius(menu::R_WIDGET).inner_margin(egui::Margin::symmetric(12, 8)).show(ui, |ui| {
                    ui.set_width(240.0);
                    ui.horizontal(|ui| {
                        ui.label(RichText::new(drive_speed_text(speed)).font(menu::bold(34.0)).color(Color32::WHITE));
                        ui.label(RichText::new(t!("ground.kmh")).font(menu::caption()).color(menu::DIM));
                        ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                            ui.label(RichText::new(drive_gear_text(gear)).font(menu::bold(22.0)).color(menu::ACCENT));
                            ui.label(RichText::new(t!("ground.gear")).font(menu::caption()).color(menu::DIM));
                        });
                    });
                });
            });
        }
        if self.mode == Mode::Drive {
            // What drives the car, for the device in hand: keys or pad buttons.
            let pad = padui::active();
            let key_of = |id: &str| {
                bind::action_in(bind::Context::Car, id)
                    .and_then(|a| self.binds.key_of(bind::Context::Car, a))
                    .map(bind::key_name)
                    .unwrap_or_else(|| "—".to_string())
            };
            let pair = |a: &str, b: &str| format!("{} / {}", key_of(a), key_of(b));
            let spec = |id: &str| padmap::CAR_LAYOUT.iter().find(|(i, _)| *i == id).map(|(_, c)| c.spec()).unwrap_or_default();
            let moving = self.vehicle.as_ref().is_some_and(|v| v.vel.length() >= character::CAR_BAILOUT_SPEED);
            let leave = if moving { t!("ground.bail_out_car") } else { t!("ground.leave_car") };
            let rows: [Vec<(String, &'static str)>; 2] = if pad {
                [
                    vec![
                        (spec("car_throttle"), t!("action.car_throttle")),
                        (spec("car_brake"), t!("action.car_brake")),
                        ("LS".into(), t!("gamepad.steer")),
                        (spec("car_handbrake"), t!("action.car_handbrake")),
                    ],
                    vec![(spec("car_enter_exit"), leave), (spec("car_horn"), t!("action.car_horn")), (spec("car_lights"), t!("action.car_lights")), (spec("camera"), t!("ground.camera"))],
                ]
            } else {
                [
                    vec![
                        (key_of("car_throttle"), t!("action.car_throttle")),
                        (key_of("car_brake"), t!("action.car_brake")),
                        (pair("car_steer_left", "car_steer_right"), t!("gamepad.steer")),
                    ],
                    vec![
                        (key_of("car_handbrake"), t!("action.car_handbrake")),
                        (key_of("car_enter_exit"), leave),
                        (key_of("car_horn"), t!("action.car_horn")),
                        (key_of("car_lights"), t!("action.car_lights")),
                        (key_of("camera"), t!("ground.camera")),
                    ],
                ]
            };
            egui::Area::new(egui::Id::unique("drive hints")).anchor(Align2::CENTER_BOTTOM, [0.0, -40.0]).interactable(false).show(ctx, |ui| {
                egui::Frame::new().fill(Color32::from_black_alpha(140)).corner_radius(menu::R_WIDGET).inner_margin(egui::Margin::symmetric(12, 7)).show(ui, |ui| {
                    ui.spacing_mut().item_spacing.y = 3.0;
                    for row in rows.iter().filter(|r| !r.is_empty()) {
                        if pad {
                            let items: Vec<(&str, &str)> = row.iter().map(|(s, w)| (s.as_str(), *w)).collect();
                            padui::prompts(ui, &items, 20.0, 12.5, menu::TEXT);
                        } else {
                            ui.horizontal(|ui| {
                                ui.spacing_mut().item_spacing.x = 6.0;
                                for (k, (key, what)) in row.iter().enumerate() {
                                    if k > 0 {
                                        ui.add_space(14.0);
                                    }
                                    menu::key_cap(ui, key);
                                    ui.label(RichText::new(*what).font(menu::label()).color(menu::TEXT));
                                }
                            });
                        }
                    }
                });
            });
        }
        // What the interact action does from here (controller button or bound key).
        let prompt: Option<String> = match self.mode {
            Mode::Walk if self.character.car_bailout.is_none() => {
                let in_reach = self.last_car.as_ref().is_some_and(|v| (v.pos - self.character.pos).length() < 4.0);
                let own_aircraft = self.plane_visible && self.plane.on_ground && (self.plane.pos - self.character.pos).length() < AIRCRAFT_REACH;
                if in_reach {
                    Some(t!("ground.re_enter_car").into())
                } else if self.police_car_in_reach().is_some() {
                    Some(t!("ground.take_police_car").into())
                } else if self.traffic_in_reach(TALK_RADIUS) {
                    Some(t!("ground.take_moving_car").into())
                } else if self.world.nearest_parked_car(self.character.pos, TALK_RADIUS).is_some() {
                    Some(t!("ground.take_car").into())
                } else if own_aircraft {
                    Some(t!("ground.re_enter_aircraft").into())
                } else if let Some(p) = self.ramp_prompt() {
                    Some(p)
                } else {
                    None
                }
            }
            _ => None,
        };
        if let Some(what) = prompt {
            let (ctx_kind, act_id, pad_spec) = (bind::Context::Foot, "interact", padmap::FOOT_LAYOUT.iter().find(|(id, _)| *id == "interact").map(|(_, c)| c.spec()).unwrap_or_else(|| "Y".to_string()));
            let key_label = bind::action_in(ctx_kind, act_id)
                .and_then(|a| self.binds.key_of(ctx_kind, a))
                .map(bind::key_name)
                .unwrap_or_else(|| "E".to_string());
            egui::Area::new(egui::Id::unique("ground prompt")).anchor(Align2::CENTER_BOTTOM, [0.0, -100.0]).interactable(false).show(ctx, |ui| {
                egui::Frame::new().fill(Color32::from_black_alpha(140)).corner_radius(menu::R_WIDGET).inner_margin(egui::Margin::symmetric(10, 5)).show(ui, |ui| {
                    ui.horizontal(|ui| {
                        if padui::active() {
                            padui::glyphs(ui, &pad_spec, 22.0);
                        } else {
                            menu::key_cap(ui, &key_label);
                        }
                        ui.label(RichText::new(what).font(menu::label()).color(menu::TEXT));
                    });
                });
            });
        }
    }

    /// The pause menu: full screen over the dimmed, stopped game. A
    /// column of big buttons on the left; the key list and the failures open
    /// in a panel beside it; Settings opens the settings screen (settings_ui.rs).
    pub(crate) fn pause_menu(&mut self, ctx: &egui::Context, act: &mut Option<PauseAct>, lat: f64, lon: f64, local: f64) {
        use egui::{Align2, Color32, RichText};
        use menu::{Page, ACCENT, DIM, TEXT};
        if self.pause_page.is_info() {
            self.pause_page = Page::Game;
        }
        if self.pause_page == Page::Settings {
            if settings_ui::show(ctx, self, true) {
                self.pause_page = Page::Game;
                self.pad_home = true;
            }
            return;
        }
        // The backdrop dims the scene (darkest behind the buttons) and keeps the mouse from the camera behind it.
        let screen = ctx.content_rect();
        egui::Area::new(egui::Id::unique("pause_dim")).order(egui::Order::Middle).fixed_pos(screen.min).show(ctx, |ui| {
            ui.allocate_response(screen.size(), egui::Sense::click());
            let p = ui.painter();
            p.rect_filled(screen, 0.0, Color32::from_black_alpha(150));
            let mut mesh = egui::Mesh::default();
            let (l, r) = (Color32::from_black_alpha(130), Color32::TRANSPARENT);
            let mid = screen.left() + screen.width() * 0.6;
            mesh.colored_vertex(screen.left_top(), l);
            mesh.colored_vertex(egui::pos2(mid, screen.top()), r);
            mesh.colored_vertex(egui::pos2(mid, screen.bottom()), r);
            mesh.colored_vertex(screen.left_bottom(), l);
            mesh.add_triangle(0, 1, 2);
            mesh.add_triangle(0, 2, 3);
            p.add(mesh);
        });
        let pad = padui::active();
        let ground = self.mode.ground();
        let margin = if screen.width() < 1100.0 { 40.0 } else { 72.0 };
        let col_w = 380.0f32.min(screen.width() * 0.4);
        egui::Area::new(egui::Id::unique("pause")).order(egui::Order::Foreground).anchor(Align2::LEFT_CENTER, [margin, 0.0]).show(ctx, |ui| {
            ui.set_width(col_w);
            menu::screen_heading(ui, t!("game.paused"));
            ui.add_space(22.0);
            ui.spacing_mut().item_spacing.y = 8.0;
            let page = self.pause_page;
            let resume = menu::big_button(ui, t!("game.resume"), Hint::of("Esc", "B"), true, false);
            if resume.clicked() {
                *act = Some(PauseAct::Resume);
            }
            if page == Page::Game {
                self.pad_home_focus(&resume);
            }
            ui.add_space(8.0);
            let pages: &[(Page, &str)] = if ground {
                &[(Page::Settings, t!("game.settings")), (Page::Controls, t!("game.controls_reference"))]
            } else {
                &[(Page::Settings, t!("game.settings")), (Page::Controls, t!("game.controls_reference")), (Page::Failures, t!("game.failures_2"))]
            };
            for &(p, text) in pages {
                let b = menu::big_button(ui, text, Hint::None, false, page == p);
                if b.clicked() {
                    self.pause_page = if page == p && p != Page::Settings { Page::Game } else { p };
                    self.pad_home = p == Page::Settings;
                }
                if page == p {
                    self.pad_home_focus(&b);
                }
            }
            ui.add_space(14.0);
            if !ground && menu::big_button(ui, t!("game.respawn_in_the_air"), Hint::of("R", ""), false, false).clicked() {
                *act = Some(PauseAct::Respawn);
            }
            // Leaving: back to the map for a new start (its Menu button goes on to the main menu).
            let leave_label = if ground { t!("game.return_to_map") } else { t!("game.end_flight") };
            if menu::big_button(ui, leave_label, Hint::Text(t!("game.pick_a_new_start")), false, false).clicked() {
                *act = Some(PauseAct::Globe);
            }
            ui.add_space(14.0);
            // Quit, quieter: a plain line rather than a big button.
            let q = ui.add(egui::Button::new(RichText::new(t!("game.quit_to_desktop")).font(menu::label()).color(DIM)).frame(false));
            if q.clicked() {
                *act = Some(PauseAct::Quit);
            }
            ui.add_space(18.0);
            if pad {
                padui::prompts(ui, &[("Dpad", tr_en("move")), ("A", tr_en("press")), ("B", tr_en("back"))], 20.0, 12.0, DIM);
            } else {
                let t = if ground { t!("game.while_on_ground_hints") } else { t!("game.while_you_fly_tab_opens") };
                ui.add(egui::Label::new(RichText::new(t).font(menu::caption()).color(DIM)).wrap());
            }
        });

        // Where and when, small in the top right corner.
        egui::Area::new(egui::Id::unique("pause_where")).order(egui::Order::Foreground).anchor(Align2::RIGHT_TOP, [-margin * 0.5, margin * 0.5]).show(ctx, |ui| {
            ui.with_layout(egui::Layout::top_down(egui::Align::Max), |ui| {
                ui.spacing_mut().item_spacing.y = 3.0;
                let where_mode = match self.mode {
                    Mode::Walk => t!("ground.on_foot"),
                    Mode::Drive => t!("ground.in_the_car"),
                    Mode::Fall => t!("fall.title_freefall"),
                    Mode::Fly | Mode::Menu => self.spec.name,
                };
                ui.label(RichText::new(where_mode).font(menu::item_title()).color(TEXT));
                ui.label(RichText::new(menu::latlon(lat, lon)).font(menu::caption()).color(DIM));
                ui.label(RichText::new(t!("game.local_2", menu::hhmm(local))).font(menu::caption()).color(DIM));
            });
        });

        // The key list or the failures, beside the buttons.
        if matches!(self.pause_page, Page::Controls | Page::Failures) {
            let x = margin + col_w + 48.0;
            let w = (screen.width() - x - margin).clamp(300.0, 820.0);
            let h = screen.height() - 2.0 * margin.max(64.0);
            egui::Area::new(egui::Id::unique("pause_page")).order(egui::Order::Foreground).fixed_pos(egui::pos2(x, margin.max(64.0))).show(ctx, |ui| {
                menu::panel().inner_margin(24.0).show(ui, |ui| {
                    ui.set_width(w - 48.0);
                    ui.set_max_height(h - 48.0);
                    let title = if self.pause_page == Page::Controls { t!("game.controls_reference") } else { t!("game.failures_2") };
                    ui.label(RichText::new(title).font(menu::page_title()).color(Color32::WHITE));
                    ui.add_space(10.0);
                    egui::ScrollArea::vertical().auto_shrink([false, true]).show(ui, |ui| {
                        if self.pause_page == Page::Controls {
                            if !self.binds.keys.is_empty() {
                                ui.label(RichText::new(t!("game.some_keys_have_been_moved")).font(menu::caption()).color(ACCENT));
                            }
                            menu::controls_list(ui);
                        } else {
                            self.failures_page(ui);
                        }
                        padui::follow_focus(ui);
                    });
                });
            });
        }
    }

    /// the flight page: the engine, fuel and power, how the aircraft is set up, and what is wrong.
    pub(crate) fn flight_page(&mut self, ui: &mut egui::Ui) {
        use egui::{Color32, RichText};
        use flightui::{big, cells, key, meter, note, tag, wide_tile, AMBER, LIT, SOFT};
        let bad = menu::BAD;
        let mut engine_btn: Option<bool> = None;
        let p = &self.plane;
        let rpm = p.prop_rate * 60.0 / std::f64::consts::TAU;
        let starting = p.starter_on || (p.prop_rate > 5.0 && !p.spec.is_jet() && p.ignition);
        cells(ui, 3, 126.0, |ui, i| match i {
            0 => {
                tag(ui, t!("game.engine"));
                let (state, col) = if p.running { (t!("game.running_2"), Color32::WHITE) } else if starting { (t!("game.starting_2"), AMBER) } else { (t!("game.off_3"), SOFT) };
                big(ui, state, "", col);
                let detail = if let Some((_, lit, n)) = p.engines() {
                    t!("game.of_lit_0", lit, n, p.throttle * 100.0)
                } else if p.spec.is_jet() {
                    format!("N1 {:.0}%  ·  {} {:.0}%", p.n1 * 100.0, t!("game.thrust_2"), p.throttle * 100.0)
                } else {
                    format!("{rpm:.0} rpm  ·  {} {:.0}%", t!("game.throttle_2"), p.throttle * 100.0)
                };
                note(ui, &detail);
                ui.add_space(2.0);
                let on = p.running || p.starter_on;
                if key(ui, if on { t!("game.shut_down") } else { t!("game.start") }, false, ui.available_width(), 28.0).on_hover_text("F4").clicked() {
                    engine_btn = Some(!on);
                }
            }
            1 => {
                tag(ui, t!("game.fuel"));
                let low = p.fuel_frac() < 0.1;
                big(ui, &format!("{:.0}", p.fuel), "kg", if low { AMBER } else { Color32::WHITE });
                ui.add_space(4.0);
                meter(ui, p.fuel_frac() as f32, if low { AMBER } else { LIT });
                ui.add_space(2.0);
                let left = match p.endurance() {
                    Some(e) => t!("game.0_kg_h_h_02", p.fuel_flow * 3600.0, (e / 3600.0) as u32, (e / 60.0) as u32 % 60),
                    None => t!("game.0_full", p.fuel_frac() * 100.0),
                };
                note(ui, &left);
            }
            _ => {
                tag(ui, t!("game.electrics"));
                let el = &p.sys.elec;
                if !el.master {
                    big(ui, t!("game.off_4"), "", SOFT);
                    note(ui, t!("game.ins_turns_the_master_on"));
                } else {
                    big(ui, &format!("{:.1}", el.volts), "V", if p.sys.powered() { Color32::WHITE } else { AMBER });
                    ui.add_space(4.0);
                    meter(ui, el.charge as f32, if el.charge < 0.2 { AMBER } else { LIT });
                    ui.add_space(2.0);
                    note(ui, &t!("game.battery_0_0_a", el.charge * 100.0, el.amps));
                }
            }
        });
        // how it is set up, one small tile each.
        let mut set: Vec<(&str, String, Color32)> = Vec::new();
        let gear = if p.gear >= 1.0 { t!("game.down_3") } else if p.gear <= 0.0 { t!("game.up_2") } else { t!("game.moving_2") };
        set.push((t!("game.gear"), gear.into(), if p.gear > 0.0 && p.gear < 1.0 { AMBER } else { Color32::WHITE }));
        match &p.spec.lever {
            Some(l) => set.push((l.label(), l.notch(p.flap_set).to_string(), Color32::WHITE)),
            None => set.push((t!("game.flaps"), format!("{:.0}°", p.flap_notch_deg()), Color32::WHITE)),
        }
        if p.spec.spoiler_cd > 0.0 {
            let sb = if p.spoilers > 0.6 { t!("game.ground") } else if p.speedbrake > 0.0 { t!("game.out_2") } else { t!("game.in") };
            set.push((t!("game.speedbrake"), sb.into(), Color32::WHITE));
        }
        set.push((t!("game.brake"), if p.parking_brake { t!("game.set").into() } else { t!("game.off_5").into() }, if p.parking_brake { AMBER } else { Color32::WHITE }));
        if !p.spec.is_jet() {
            set.push((t!("game.mixture"), format!("{:.0}%", p.mixture * 100.0), Color32::WHITE));
        }
        if p.spec.chute.is_some() {
            let c = if p.spoilers > 0.0 { t!("game.out_3") } else if p.chute_spent { t!("game.gone_2") } else { t!("game.packed_2") };
            set.push((t!("game.drag_chute_2"), c.into(), Color32::WHITE));
        }
        set.push((t!("game.mass"), format!("{:.0} kg", p.mass()), if p.cg_excess() != 0.0 { bad } else { Color32::WHITE }));
        cells(ui, set.len(), 58.0, |ui, i| {
            let (k, v, col) = &set[i];
            tag(ui, k);
            ui.label(RichText::new(v).font(menu::semibold(17.0)).color(*col));
        });
        // what is wrong, only when something is.
        let mut wrong: Vec<(String, Color32)> = Vec::new();
        if self.crashed {
            wrong.push((t!("game.crashed_r_to_respawn").into(), bad));
        }
        if p.sys.fail.any() {
            for i in (0..systems::Failures::N).filter(|&i| p.sys.fail.get(i)) {
                wrong.push((systems::Failures::label(i).to_string(), bad));
            }
        }
        for l in p.dmg.report() {
            wrong.push((l, AMBER));
        }
        if p.cg_excess() != 0.0 {
            wrong.push((t!("game.out_of_balance").into(), bad));
        }
        if !wrong.is_empty() {
            wide_tile(ui, |ui| {
                tag(ui, t!("game.needs_attention"));
                ui.horizontal_wrapped(|ui| {
                    ui.spacing_mut().item_spacing = egui::vec2(6.0, 6.0);
                    for (text, col) in &wrong {
                        egui::Frame::new().fill(col.gamma_multiply(0.18)).corner_radius(flightui::R_IN).inner_margin(egui::Margin::symmetric(10, 5)).show(ui, |ui| {
                            ui.label(RichText::new(text).font(menu::medium(13.5)).color(*col));
                        });
                    }
                });
            });
        }
        match engine_btn {
            Some(true) => self.plane.start_engine(),
            Some(false) => self.plane.stop_engine(),
            None => {}
        }
    }

    /// the go to page: start again here, find a place, the airports near and far.
    pub(crate) fn places_page(&mut self, ui: &mut egui::Ui, act: &mut Option<PauseAct>) {
        use flightui::{cells, chip, key, note, tag, GAP};
        let w = (ui.available_width() - GAP) * 0.5;
        ui.horizontal(|ui| {
            ui.spacing_mut().item_spacing.x = GAP;
            if key(ui, t!("game.respawn_here"), false, w, 40.0).on_hover_text("R").clicked() {
                *act = Some(PauseAct::Respawn);
            }
            if key(ui, t!("game.search_a_place"), true, w, 40.0).on_hover_text("G").clicked() {
                *act = Some(PauseAct::GoTo);
            }
        });
        ui.add_space(10.0);
        tag(ui, t!("game.nearest_airports"));
        let db = airports::Db::get();
        let (la, lo, _) = geo::pos_to_lla(self.plane.pos);
        let near: Vec<(u32, f64)> = db.near(la.to_degrees(), lo.to_degrees(), 120_000.0).into_iter().filter(|(i, _)| { let a = &db.apts[*i as usize]; a.any_paved() || a.kind > 0 }).take(6).collect();
        if near.is_empty() {
            note(ui, t!("game.no_airfield_within_120_km"));
        }
        let here = geo::enu(self.plane.pos);
        for row in near.chunks(3) {
            cells(ui, 3, 96.0, |ui, k| {
                let Some(&(i, d)) = row.get(k) else { return };
                let a = &db.apts[i as usize];
                let to = geo::lla_to_pos(a.lat.to_radians(), a.lon.to_radians(), 0.0) - self.plane.pos;
                let brg = to.dot(here.0).atan2(to.dot(here.1)).to_degrees().rem_euclid(360.0);
                ui.horizontal(|ui| {
                    ui.label(egui::RichText::new(&a.ident).font(menu::semibold(17.0)).color(egui::Color32::WHITE));
                    ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                        ui.label(egui::RichText::new(format!("{:.0} km  {brg:03.0}°", d / 1000.0)).font(menu::caption()).color(flightui::SOFT));
                    });
                });
                note(ui, &a.name);
                ui.add_space(2.0);
                ui.horizontal(|ui| {
                    ui.spacing_mut().item_spacing.x = 6.0;
                    let bw = (ui.available_width() - 6.0) * 0.5;
                    if key(ui, t!("game.runway"), false, bw, 26.0).on_hover_text(t!("game.line_up_on_the_runway")).clicked() {
                        *act = Some(PauseAct::Airport(i, false));
                    }
                    if key(ui, t!("game.final"), false, bw, 26.0).on_hover_text(t!("game.start_on_a_final_approach")).clicked() {
                        *act = Some(PauseAct::Airport(i, true));
                    }
                });
            });
        }
        ui.add_space(8.0);
        tag(ui, t!("game.airports_around_the_world"));
        let hint = if padui::active() { "" } else { t!("game.shift_click_for_a_final") };
        ui.horizontal_wrapped(|ui| {
            ui.spacing_mut().item_spacing = egui::vec2(4.0, 4.0);
            for (code, name) in menu::AIRPORTS {
                if let Some(i) = db.find(code) {
                    if chip(ui, code, true, false).on_hover_text(format!("{}{hint}", tr_en(name))).clicked() {
                        *act = Some(PauseAct::Airport(i, ui.input(|inp| inp.modifiers.shift)));
                    }
                }
            }
        });
        ui.add_space(10.0);
        tag(ui, t!("game.fly_to"));
        ui.horizontal_wrapped(|ui| {
            ui.spacing_mut().item_spacing = egui::vec2(4.0, 4.0);
            for (name, la, lo) in menu::QUICK {
                if chip(ui, tr_en(name), false, false).clicked() {
                    *act = Some(PauseAct::FlyTo(*la, *lo, name));
                }
            }
        });
    }

    /// What the airport panel says: the airfield, the runway in use and the
    /// wind, and on the way in a guide down the approach (distance, which side
    /// of the centreline, above or below the 3° glide path); on the ground,
    /// where on the airfield the aircraft is. (text, colour: 0 plain, 1 good, 2 caution, 3 warning)
    pub(crate) fn airport_hud(&self) -> Option<Vec<(String, u8)>> {
        if self.crashed {
            return None;
        }
        let f = self.world.airfield_near(self.plane.pos, 18_000.0)?;
        let g = &f.geo;
        let a = g.apt();
        let mut out = vec![(format!("{}  {}", a.code(), a.name), 0u8)];
        let wind_kt = self.wx.wind * 1.94384;
        let wind = if wind_kt < 1.0 { t!("game.calm").to_string() } else { format!("{:03.0}°/{:.0} kt", self.wx.wind_from, wind_kt) };
        let moving = 0;
        let active = g.active(self.wx.wind_from as f32, (self.wx.wind * 1.94384) as f32).map(|(ri, e)| t!("game.runway_in_use", g.runways[ri].ident[e])).unwrap_or_else(|| t!("game.no_runway_on_the_map").into());
        out.push((t!("game.wind_elevation_ft_aircraft_moving", g.elev * 3.28084, moving, active = active, wind = wind), 0));
        let p = g.local(self.plane.pos);
        let alt = geo::pos_to_lla(self.plane.pos).2 as f32;
        let fw = self.plane.forward();
        let hd = glam::Vec2::new(fw.dot(g.e) as f32, fw.dot(g.n) as f32).normalize_or_zero();
        if self.plane.on_ground || alt - g.h(p) < 3.0 {
            if let Some(ri) = g.on_runway(p, 0.0) {
                let r = &g.runways[ri];
                let e = if hd.dot(r.dir) >= 0.0 { 0 } else { 1 };
                let (s, _) = r.local(p);
                let left = if e == 0 { r.len - s } else { s };
                out.push((t!("game.on_runway_m_of_runway", r.ident[e], left), 1));
            } else if let Some(h) = g.holds.iter().find(|h| (h.p - p).length() < 25.0) {
                let r = &g.runways[h.rwy as usize];
                out.push((t!("game.holding_point_runway", r.name()), 2));
            }
            return Some(out);
        }
        // The runway end ahead that we are lined up with best.
        let mut best: Option<(f32, usize, usize)> = None;
        for (ri, r) in g.runways.iter().enumerate() {
            for e in 0..2 {
                let (thr, dir) = r.end(e);
                let along = (thr - p).dot(dir);
                let x = (p - thr).dot(airports::right_of(dir));
                if along > -200.0 && along < 20_000.0 && hd.dot(dir) > 0.75 && x.abs() < along.max(0.0) * 0.25 + 300.0 && best.map(|b| along < b.0).unwrap_or(true) {
                    best = Some((along, ri, e));
                }
            }
        }
        if let Some((along, ri, e)) = best {
            let r = &g.runways[ri];
            let (thr, dir) = r.end(e);
            let x = (p - thr).dot(airports::right_of(dir));
            let h = alt - g.h(thr);
            let aim = (along + airports::aim_dist(r.len)).max(1.0);
            let gs = h.atan2(aim).to_degrees();
            let dev = gs - 3.0;
            let side = if x.abs() < 0.01 * along.max(300.0) + 5.0 { t!("game.on_the_centreline").to_string() } else { t!("game.m_of_the_centreline", x.abs(), if x > 0.0 { t!("game.right") } else { t!("game.left") }) };
            let glide = if dev.abs() < 0.3 { t!("game.on_glide_path").to_string() } else if dev > 0.0 { t!("game.high", dev) } else { t!("game.low", -dev) };
            let col = if dev < -0.7 || x.abs() > 0.06 * along + 30.0 { 3 } else if dev.abs() > 0.3 { 2 } else { 1 };
            out.push((t!("game.runway_nm_ft_above_it", r.ident[e], along.max(0.0) / 1852.0, side, glide, h * 3.28084), col));
        }
        Some(out)
    }
}
