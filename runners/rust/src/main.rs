// Minimal runner: prints the application config as canonical JSON-like string
mod vehicle_config;
use std::fs::File;
use std::io::Write;

fn to_json() -> String {
    let cfg = vehicle_config::vehicle_config();
    // Use a single format! with properly escaped quotes for a valid Rust string
    format!(
        "{{\n  \"variantId\": \"{}\",\n  \"speedLimiter\": {},\n  \"camera\": {{\n    \"fx\": {:.6},\n    \"fy\": {:.6},\n    \"cx\": {:.6},\n    \"cy\": {:.6}\n  }},\n  \"features\": {{\n    \"sportMode\": {},\n    \"laneAssist\": {},\n    \"autoPark\": {}\n  }}\n}}\n",
        cfg.variant_id,
        cfg.speed_limiter,
        cfg.camera.fx,
        cfg.camera.fy,
        cfg.camera.cx,
        cfg.camera.cy,
        if cfg.features.sport_mode { "true" } else { "false" },
        if cfg.features.lane_assist { "true" } else { "false" },
        if cfg.features.auto_park { "true" } else { "false" }
    )
}

fn main() {
    // Parse --out <path>
    let mut out_path: Option<String> = None;
    let args: Vec<String> = std::env::args().collect();
    let mut i = 1;
    while i < args.len() {
        if args[i] == "--out" && i + 1 < args.len() {
            out_path = Some(args[i + 1].clone());
            i += 1;
        }
        i += 1;
    }

    let json = to_json();
    match out_path {
        None => print!("{}", json),
        Some(p) => {
            let mut f = File::create(p).expect("failed to create output file");
            f.write_all(json.as_bytes()).expect("failed to write output");
        }
    }
}