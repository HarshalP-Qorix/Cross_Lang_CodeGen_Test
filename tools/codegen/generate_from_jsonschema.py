#!/usr/bin/env python3
import argparse, json
from pathlib import Path

CPP_HEADER = r"""
// Auto-generated application header (no test logic)
#pragma once
#include <string>
#include <cstdint>

namespace vehcfg {

struct Camera {
  double fx;
  double fy;
  double cx;
  double cy;
};

struct Features {
  bool sportMode;
  bool laneAssist;
  bool autoPark;
};

struct VehicleConfig {
  std::string variantId;
  int speedLimiter;
  Camera camera;
  Features features;
};

extern const VehicleConfig VEHICLE_CONFIG; // provided in .cpp

} // namespace vehcfg
"""

CPP_SOURCE_TMPL = r"""
// Auto-generated application source (no test logic)
#include "vehicle_config.hpp"

namespace vehcfg {

const VehicleConfig VEHICLE_CONFIG = {
  /* variantId */ std::string("__VARIANT_ID__"),
  /* speedLimiter */ __SPEED_LIMITER__,
  /* camera */ Camera{ __FX__, __FY__, __CX__, __CY__ },
  /* features */ Features{ __SPORT__, __LANE__, __PARK__ }
};

} // namespace vehcfg
"""

RUST_MODULE_TMPL = r"""
// Auto-generated application module (no test logic)
#[derive(Debug, Clone)]
pub struct Camera { pub fx: f64, pub fy: f64, pub cx: f64, pub cy: f64 }
#[derive(Debug, Clone)]
pub struct Features { pub sport_mode: bool, pub lane_assist: bool, pub auto_park: bool }
#[derive(Debug, Clone)]
pub struct VehicleConfig {
    pub variant_id: String,
    pub speed_limiter: i64,
    pub camera: Camera,
    pub features: Features,
}

pub fn vehicle_config() -> VehicleConfig {
    VehicleConfig {
        variant_id: "__VARIANT_ID__".to_string(),
        speed_limiter: __SPEED_LIMITER__,
        camera: Camera { fx: __FX__, fy: __FY__, cx: __CX__, cy: __CY__ },
        features: Features { sport_mode: __SPORT__, lane_assist: __LANE__, auto_park: __PARK__ },
    }
}
"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--schema', required=True)
    ap.add_argument('--config', required=True)
    ap.add_argument('--out-cpp', required=True)
    ap.add_argument('--out-rust', required=True)
    args = ap.parse_args()

    cfg = json.load(open(args.config, 'r', encoding='utf-8'))
    cam = cfg['camera']; feat = cfg['features']

    cpp_src = (CPP_SOURCE_TMPL
        .replace('__VARIANT_ID__', str(cfg['variantId']).replace('"','\\"'))
        .replace('__SPEED_LIMITER__', str(int(cfg['speedLimiter'])))
        .replace('__FX__', str(float(cam['fx'])))
        .replace('__FY__', str(float(cam['fy'])))
        .replace('__CX__', str(float(cam['cx'])))
        .replace('__CY__', str(float(cam['cy'])))
        .replace('__SPORT__', 'true' if feat.get('sportMode', False) else 'false')
        .replace('__LANE__', 'true' if feat.get('laneAssist', False) else 'false')
        .replace('__PARK__', 'true' if feat.get('autoPark', False) else 'false')
    )

    rs_src = (RUST_MODULE_TMPL
        .replace('__VARIANT_ID__', str(cfg['variantId']))
        .replace('__SPEED_LIMITER__', str(int(cfg['speedLimiter'])))
        .replace('__FX__', str(float(cam['fx'])))
        .replace('__FY__', str(float(cam['fy'])))
        .replace('__CX__', str(float(cam['cx'])))
        .replace('__CY__', str(float(cam['cy'])))
        .replace('__SPORT__', 'true' if feat.get('sportMode', False) else 'false')
        .replace('__LANE__', 'true' if feat.get('laneAssist', False) else 'false')
        .replace('__PARK__', 'true' if feat.get('autoPark', False) else 'false')
    )

    out_cpp_inc = Path(args.out_cpp) / 'include'; out_cpp_src = Path(args.out_cpp) / 'src'
    out_rs_src = Path(args.out_rust) / 'src'
    out_cpp_inc.mkdir(parents=True, exist_ok=True)
    out_cpp_src.mkdir(parents=True, exist_ok=True)
    out_rs_src.mkdir(parents=True, exist_ok=True)

    (out_cpp_inc / 'vehicle_config.hpp').write_text(CPP_HEADER, encoding='utf-8')
    (out_cpp_src / 'vehicle_config.cpp').write_text(cpp_src, encoding='utf-8')
    (out_rs_src / 'vehicle_config.rs').write_text(rs_src, encoding='utf-8')

if __name__ == '__main__':
    main()
