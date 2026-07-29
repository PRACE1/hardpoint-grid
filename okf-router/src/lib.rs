use regex::Regex;
use serde::{Deserialize, Serialize};

#[derive(Serialize, Deserialize, Debug)]
pub struct OkfPayload {
    pub file_path: String,
    pub sanitized_content: String,
    pub redaction_count: usize,
}

pub fn strip_pii(text: &str) -> (String, usize) {
    let mut redaction_count = 0;
    
    // Regex for standard Email formats
    let email_regex = Regex::new(r"(?i)[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}").unwrap();
    // Regex for standard US Phone Numbers
    let phone_regex = Regex::new(r"\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}").unwrap();
    // Regex for standard US Social Security Numbers
    let ssn_regex = Regex::new(r"\d{3}-\d{2}-\d{4}").unwrap();

    let mut sanitized = text.to_string();

    let email_matches = email_regex.find_iter(&sanitized).count();
    sanitized = email_regex.replace_all(&sanitized, "[REDACTED_EMAIL]").to_string();
    redaction_count += email_matches;

    let phone_matches = phone_regex.find_iter(&sanitized).count();
    sanitized = phone_regex.replace_all(&sanitized, "[REDACTED_PHONE]").to_string();
    redaction_count += phone_matches;

    let ssn_matches = ssn_regex.find_iter(&sanitized).count();
    sanitized = ssn_regex.replace_all(&sanitized, "[REDACTED_SSN]").to_string();
    redaction_count += ssn_matches;

    (sanitized, redaction_count)
}

pub fn structure_payload(file_path: &str, raw_content: &str) -> OkfPayload {
    let (sanitized_content, redaction_count) = strip_pii(raw_content);
    
    OkfPayload {
        file_path: file_path.to_string(),
        sanitized_content,
        redaction_count,
    }
}
