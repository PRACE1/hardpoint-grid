use vda_indexer::run_stress_test;
use okf_router::structure_payload;

fn main() {
    println!("HARDPOINT GRID OS - Luthier Cage Initialized.");
    
    // ---------------------------------------------------------
    // TEST 1: The PII Redaction Engine (OKF Protocol)
    // ---------------------------------------------------------
    println!("Initiating OKF Protocol: PII Redaction Engine Test...");
    let sample_file_path = "C:\\EnterpriseData\\HR_Records\\employee_01.txt";
    let sensitive_content = "Contact John Doe at john.doe@enterprise.com or call (555) 123-4567. SSN: 123-45-6789. Do not share.";
    
    println!("Raw Content: {}", sensitive_content);
    
    let okf_payload = structure_payload(sample_file_path, sensitive_content);
    
    println!("Sanitized Content: {}", okf_payload.sanitized_content);
    println!("Redaction Count: {}", okf_payload.redaction_count);
    println!("OKF JSON Payload Ready for LLM.");
    println!("--------------------------------------------------");

    // ---------------------------------------------------------
    // TEST 2: VDA Stress Test
    // ---------------------------------------------------------
    println!("Initiating VDA Stress Test...");
    let target_path = "C:\\Users";
    
    println!("Target Path: {}", target_path);
    println!("Mapping files via multi-threaded OKF traversal...");

    let result = run_stress_test(target_path);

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
