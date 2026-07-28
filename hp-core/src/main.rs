use vda_indexer::run_stress_test;

fn main() {
    println!("HARDPOINT GRID OS - Luthier Cage Initialized.");
    println!("Initiating VDA Stress Test...");
    
    // Target the user's home directory or the entire C:\ drive for the stress test.
    // We will test the C:\Users drive to avoid permission errors on protected system files,
    // while still providing a massive file count for the benchmark.
    let target_path = "C:\\Users";
    
    println!("Target Path: {}", target_path);
    println!("Mapping files via multi-threaded OKF traversal...");

    let result = run_stress_test(target_path);

    println!("--------------------------------------------------");
    println!("STRESS TEST COMPLETE");
    println!("Files Indexed: {}", result.file_count);
    println!("Directories Indexed: {}", result.dir_count);
    println!("Time Elapsed: {} ms", result.elapsed_ms);
    
    if result.elapsed_ms > 0 {
        let files_per_sec = (result.file_count as u128 * 1000) / result.elapsed_ms;
        println!("Ingestion Velocity: {} files/sec", files_per_sec);
    }
    println!("--------------------------------------------------");
}
