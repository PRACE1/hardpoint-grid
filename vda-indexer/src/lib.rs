use jwalk::WalkDir;
use std::time::Instant;

pub struct IndexResult {
    pub file_count: usize,
    pub dir_count: usize,
    pub elapsed_ms: u128,
}

pub fn run_stress_test(target_path: &str) -> IndexResult {
    let start_time = Instant::now();
    
    // We use jwalk for parallelized directory traversal. 
    // This bypasses single-threaded OS bottlenecks and maxes out the CPU/SSD read queue.
    let mut file_count = 0;
    let mut dir_count = 0;

    for entry in WalkDir::new(target_path).skip_hidden(false) {
        if let Ok(e) = entry {
            if e.file_type().is_file() {
                file_count += 1;
            } else if e.file_type().is_dir() {
                dir_count += 1;
            }
        }
    }

    let elapsed_ms = start_time.elapsed().as_millis();

    IndexResult {
        file_count,
        dir_count,
        elapsed_ms,
    }
}
