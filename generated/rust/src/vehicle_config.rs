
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
        variant_id: "ST_X1".to_string(),
        speed_limiter: 180,
        camera: Camera { fx: 1010.25, fy: 1008.75, cx: 640.0, cy: 360.0 },
        features: Features { sport_mode: true, lane_assist: true, auto_park: false },
    }
}
