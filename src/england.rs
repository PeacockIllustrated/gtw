//! England: the region the game is built up in most detail.
//!
//! The world streams the whole Earth, so England was always playable. What
//! this module adds is the knowledge of where England is, so the data sources
//! can do better there than they do everywhere else:
//!
//! - elevation comes from zoom 15 terrain tiles (about 2.9 m a sample at
//!   53 degrees north) instead of zoom 14 (5.7 m). The tiles are built from the
//!   Environment Agency's 2 m LIDAR composite in England, so the extra zoom is
//!   real detail: embankments, cuttings, quaysides, river banks. Elsewhere
//!   zoom 15 is mostly resampled 30 m data and not worth four times the
//!   downloads (see `Sources::elev_raw`);
//! - a start in England streams imagery and ground mesh to zoom 19 by default
//!   (zoom 17 elsewhere), see `default_max_zoom`.
//!
//! The outline is a hand-drawn polygon a few kilometres outside the coast and
//! the Welsh and Scottish borders. It only chooses a data source, so being a
//! little generous costs a few downloads and nothing else.

use crate::geo::TileId;

/// Zoom of the elevation tiles used inside England.
pub const ELEV_ZOOM: u8 = 15;

/// Deepest imagery and mesh zoom for a start in England, unless `--max-zoom`
/// says otherwise.
pub const MAX_ZOOM: u8 = 19;

/// (latitude, longitude) in degrees, clockwise from Berwick-upon-Tweed.
pub const OUTLINE: &[(f64, f64)] = &[
    // North Sea coast
    (55.85, -1.85),
    (55.60, -1.50),
    (55.00, -1.20),
    (54.50, -0.40),
    (54.10, 0.05),
    (53.60, 0.30),
    (53.00, 0.50),
    (53.05, 1.00),
    (52.95, 1.50),
    (52.60, 1.90),
    (52.00, 1.75),
    (51.70, 1.30),
    (51.40, 1.55),
    // Channel coast
    (51.10, 1.50),
    (50.85, 1.00),
    (50.65, 0.30),
    (50.70, -0.80),
    (50.50, -1.30),
    (50.50, -2.00),
    (50.45, -2.50),
    (50.60, -3.00),
    (50.15, -3.60),
    (50.20, -4.50),
    // the Lizard, the Isles of Scilly, Land's End
    (49.80, -5.00),
    (49.80, -6.50),
    (50.05, -6.50),
    (50.10, -5.80),
    // north Cornwall and Devon, Lundy
    (50.60, -5.10),
    (51.05, -4.65),
    (51.25, -4.75),
    (51.28, -3.70),
    // up the Bristol Channel and the Severn
    (51.40, -3.00),
    (51.62, -2.68),
    // the Welsh border
    (51.85, -2.68),
    (51.98, -3.10),
    (52.45, -3.25),
    (52.75, -3.20),
    (52.98, -3.15),
    (52.95, -2.72),
    (53.10, -2.90),
    (53.30, -3.15),
    // Irish Sea coast
    (53.45, -3.30),
    (53.90, -3.20),
    (54.05, -3.40),
    (54.50, -3.75),
    (54.90, -3.60),
    // the Solway and the Scottish border
    (55.00, -3.08),
    (55.20, -2.70),
    (55.37, -2.50),
    (55.48, -2.20),
    (55.66, -2.30),
    (55.78, -2.12),
    (55.83, -2.05),
];

/// The outline's bounding box: (south, west, north, east) in degrees.
pub const BOUNDS: (f64, f64, f64, f64) = (49.80, -6.50, 55.85, 1.90);

/// Whether a point (degrees) is in England.
pub fn contains(lat: f64, lon: f64) -> bool {
    if lat < BOUNDS.0 || lat > BOUNDS.2 || lon < BOUNDS.1 || lon > BOUNDS.3 {
        return false;
    }
    // Even-odd ray cast along the parallel through the point.
    let mut inside = false;
    let n = OUTLINE.len();
    for i in 0..n {
        let (a, b) = (OUTLINE[i], OUTLINE[(i + 1) % n]);
        if (a.0 > lat) != (b.0 > lat) {
            let x = a.1 + (lat - a.0) / (b.0 - a.0) * (b.1 - a.1);
            if lon < x {
                inside = !inside;
            }
        }
    }
    inside
}

/// Whether any of a tile is in England (its centre or a corner; the outline
/// has no feature finer than a zoom 14 tile).
pub fn covers(id: TileId) -> bool {
    [(0.5, 0.5), (0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0)].iter().any(|&(u, v)| {
        let (lat, lon) = id.lat_lon(u, v);
        contains(lat.to_degrees(), lon.to_degrees())
    })
}

/// The deepest zoom to stream for a start at this point (degrees) when the
/// player did not ask for one.
pub fn default_max_zoom(lat: f64, lon: f64) -> u8 {
    if contains(lat, lon) { MAX_ZOOM } else { 17 }
}

/// Four zoom z+1 child tiles (n x n samples each, in `TileId::children`
/// order: top left, top right, bottom left, bottom right) joined into the
/// 2n x 2n samples of their parent.
pub fn stitch(children: [&[f32]; 4], n: usize) -> Vec<f32> {
    let w = 2 * n;
    let mut out = vec![0f32; w * w];
    for (k, c) in children.iter().enumerate() {
        let (ox, oy) = ((k % 2) * n, (k / 2) * n);
        for j in 0..n {
            out[(oy + j) * w + ox..(oy + j) * w + ox + n].copy_from_slice(&c[j * n..(j + 1) * n]);
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_towns_of_england_are_in() {
        for (name, lat, lon) in [
            ("London", 51.5074, -0.1278),
            ("Newcastle upon Tyne", 54.9783, -1.6178),
            ("Berwick-upon-Tweed", 55.7700, -2.0050),
            ("Carlisle", 54.8925, -2.9329),
            ("Penzance", 50.1188, -5.5376),
            ("Hugh Town, Scilly", 49.9140, -6.3150),
            ("Land's End", 50.0660, -5.7140),
            ("Chester", 53.1934, -2.8931),
            ("Hereford", 52.0565, -2.7160),
            ("Bristol", 51.4545, -2.5879),
            ("Weston-super-Mare", 51.3460, -2.9770),
            ("Dover", 51.1279, 1.3134),
            ("Lowestoft", 52.4810, 1.7530),
            ("Cromer", 52.9310, 1.3010),
            ("Spurn Head", 53.5780, 0.1180),
            ("Whitby", 54.4863, -0.6133),
            ("Holy Island", 55.6700, -1.8000),
            ("Barrow-in-Furness", 54.1108, -3.2261),
            ("St Bees Head", 54.5130, -3.6300),
            ("Ventnor, Isle of Wight", 50.5950, -1.2060),
            ("Portland Bill", 50.5140, -2.4560),
            ("Lizard Point", 49.9590, -5.2060),
            ("Lundy", 51.1800, -4.6700),
            ("Kielder", 55.2340, -2.5800),
            ("Scafell Pike", 54.4542, -3.2116),
            ("Birmingham", 52.4862, -1.8904),
            ("Team Valley, Gateshead", 54.9330, -1.6237),
        ] {
            assert!(contains(lat, lon), "{name} should be in England");
        }
    }

    #[test]
    fn the_neighbours_are_out() {
        for (name, lat, lon) in [
            ("Edinburgh", 55.9533, -3.1883),
            ("Glasgow", 55.8642, -4.2518),
            ("Dumfries", 55.0700, -3.6050),
            ("Hawick", 55.4270, -2.7870),
            ("Cardiff", 51.4816, -3.1791),
            ("Swansea", 51.6214, -3.9436),
            ("Monmouth", 51.8120, -2.7160),
            ("Wrexham", 53.0460, -2.9930),
            ("Aberystwyth", 52.4153, -4.0829),
            ("Douglas, Isle of Man", 54.1500, -4.4800),
            ("Dublin", 53.3498, -6.2603),
            ("Calais", 50.9513, 1.8587),
            ("Paris", 48.8566, 2.3522),
            ("San Francisco", 37.7749, -122.4194),
        ] {
            assert!(!contains(lat, lon), "{name} should not be in England");
        }
    }

    #[test]
    fn the_outline_stays_inside_its_bounds() {
        for &(lat, lon) in OUTLINE {
            assert!(lat >= BOUNDS.0 && lat <= BOUNDS.2 && lon >= BOUNDS.1 && lon <= BOUNDS.3);
        }
    }

    #[test]
    fn tiles_follow_the_outline() {
        let d = |la: f64, lo: f64| TileId::at(la.to_radians(), lo.to_radians(), 14);
        assert!(covers(d(51.5074, -0.1278)));
        assert!(covers(d(54.9783, -1.6178)));
        assert!(!covers(d(55.9533, -3.1883)));
        assert!(!covers(d(48.8566, 2.3522)));
    }

    #[test]
    fn a_start_in_england_streams_deeper() {
        assert_eq!(default_max_zoom(53.4808, -2.2426), MAX_ZOOM);
        assert_eq!(default_max_zoom(37.8085, -122.4650), 17);
    }

    #[test]
    fn four_children_make_their_parent() {
        // children numbered 1..4, two samples a side
        let c: Vec<Vec<f32>> = (1..=4).map(|k| vec![k as f32; 4]).collect();
        let out = stitch([&c[0], &c[1], &c[2], &c[3]], 2);
        #[rustfmt::skip]
        assert_eq!(out, vec![
            1.0, 1.0, 2.0, 2.0,
            1.0, 1.0, 2.0, 2.0,
            3.0, 3.0, 4.0, 4.0,
            3.0, 3.0, 4.0, 4.0,
        ]);
        // and rows keep their order inside a child
        let a = [1.0, 2.0, 3.0, 4.0];
        let z = [0.0; 4];
        let out = stitch([&a, &z, &z, &z], 2);
        assert_eq!(&out[0..2], &[1.0, 2.0]);
        assert_eq!(&out[4..6], &[3.0, 4.0]);
    }
}
