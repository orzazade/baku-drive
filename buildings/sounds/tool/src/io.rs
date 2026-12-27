//! Read any recording as two channels of f64 at 44.1 kHz; write 16 bit FLAC.
use std::{fs, path::Path};
use symphonia::core::{audio::SampleBuffer, codecs::DecoderOptions, formats::FormatOptions, io::MediaSourceStream, meta::MetadataOptions, probe::Hint};

pub const RATE: f64 = 44100.0;

/// One list of samples per channel, all of the same length.
pub type Sound = Vec<Vec<f64>>;

pub struct Raw {
    pub rate: u32,
    pub ch: Sound,
}

pub fn read_raw(path: &Path) -> Raw {
    let file = fs::File::open(path).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
    let mut hint = Hint::new();
    if let Some(e) = path.extension() {
        hint.with_extension(&e.to_string_lossy().to_lowercase());
    }
    let mss = MediaSourceStream::new(Box::new(file), Default::default());
    let probed = symphonia::default::get_probe()
        .format(&hint, mss, &FormatOptions { enable_gapless: true, ..Default::default() }, &MetadataOptions::default())
        .unwrap_or_else(|e| panic!("{}: {e}", path.display()));
    let mut format = probed.format;
    let track = format.default_track().expect("no track").clone();
    let mut dec = symphonia::default::get_codecs().make(&track.codec_params, &DecoderOptions::default()).expect("no decoder");
    let (mut rate, mut ch): (u32, Sound) = (track.codec_params.sample_rate.unwrap_or(44100), vec![]);
    while let Ok(p) = format.next_packet() {
        if p.track_id() != track.id {
            continue;
        }
        let Ok(buf) = dec.decode(&p) else { continue };
        let spec = *buf.spec();
        rate = spec.rate;
        let n = spec.channels.count();
        if ch.is_empty() {
            ch = vec![vec![]; n];
        }
        let mut sb = SampleBuffer::<f64>::new(buf.capacity() as u64, spec);
        sb.copy_interleaved_ref(buf);
        for f in sb.samples().chunks_exact(n) {
            for (c, s) in ch.iter_mut().zip(f) {
                c.push(*s);
            }
        }
    }
    Raw { rate, ch }
}

/// Windowed sinc, 48 zero crossings: clean enough for one pass from 48 or 96 kHz.
pub fn resample(x: &[f64], from: u32, to: u32) -> Vec<f64> {
    if from == to {
        return x.to_vec();
    }
    let mut g = (from, to);
    while g.1 != 0 { g = (g.1, g.0 % g.1); }
    // sample i of the new sound lies at i * down / up of the old one: only `up` different places between two samples
    let (up, down) = ((to / g.0) as usize, (from / g.0) as usize);
    let cut = (up as f64 / down as f64).min(1.0) * 0.97;
    let half = (48.0 / cut).ceil() as i64;
    let taps: Vec<Vec<f64>> = (0..up)
        .map(|p| {
            (-half + 1..=half)
                .map(|k| {
                    let d = p as f64 / up as f64 - k as f64;
                    let a = std::f64::consts::PI * d * cut;
                    let w = 0.5 + 0.5 * (std::f64::consts::PI * d / half as f64).cos();
                    w * cut * if a.abs() < 1e-9 { 1.0 } else { a.sin() / a }
                })
                .collect()
        })
        .collect();
    (0..x.len() * up / down)
        .map(|i| {
            let first = (i * down / up) as i64 - half + 1;
            taps[i * down % up].iter().enumerate().map(|(j, t)| { let k = first + j as i64; if k >= 0 && (k as usize) < x.len() { t * x[k as usize] } else { 0.0 } }).sum()
        })
        .collect()
}

pub fn read(path: &Path) -> Sound {
    let r = read_raw(path);
    r.ch.iter().map(|c| resample(c, r.rate, RATE as u32)).collect()
}

/// A small steady noise (one step of 16 bit, triangular) hides the steps of rounding; same every time.
pub fn to_i16(x: &Sound, seed: u64) -> Vec<Vec<i32>> {
    let mut r = crate::dsp::Rng::new(seed);
    x.iter()
        .map(|c| c.iter().map(|s| (s * 32767.0 + (r.unit() - r.unit()) * 0.5).round().clamp(-32768.0, 32767.0) as i32).collect())
        .collect()
}

pub fn write_flac(path: &Path, x: &Sound, rate: u32) {
    use flacenc::{component::BitRepr, error::Verify};
    let q = to_i16(x, 7);
    let mut inter = Vec::with_capacity(q[0].len() * q.len());
    for i in 0..q[0].len() {
        for c in &q {
            inter.push(c[i]);
        }
    }
    let mut cfg = flacenc::config::Encoder::default();
    cfg.subframe_coding.qlpc.lpc_order = 12;
    let cfg = cfg.into_verified().expect("config");
    let src = flacenc::source::MemSource::from_samples(&inter, q.len(), 16, rate as usize);
    let stream = flacenc::encode_with_fixed_block_size(&cfg, src, cfg.block_size).expect("encode");
    let mut sink = flacenc::bitsink::ByteSink::new();
    stream.write(&mut sink).expect("write");
    let mut bytes = sink.as_slice().to_vec();
    // The writer counts the shorter last block as the smallest one. The format says to leave it out,
    // and some readers then refuse the file: smallest = largest, as every other block has that size.
    let (a, b) = (bytes[10], bytes[11]);
    (bytes[8], bytes[9]) = (a, b);
    fs::write(path, bytes).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
}
