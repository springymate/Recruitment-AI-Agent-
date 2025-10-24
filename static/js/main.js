// Main JavaScript for Recruitment AI Agent

// Global variables
let currentJdId = null;
let currentResumes = [];
let currentSessionId = null;
let currentResults = null;

// DOM elements - safely get elements
let uploadJdForm, manualJdForm, generateJdForm, uploadResumesForm, analyzeBtn;
let loadingSection, resultsSection, analysisSection, noDataMessage;

function initializeDOMElements() {
    uploadJdForm = document.getElementById('uploadJdForm');
    manualJdForm = document.getElementById('manualJdForm');
    generateJdForm = document.getElementById('generateJdForm');
    uploadResumesForm = document.getElementById('uploadResumesForm');
    analyzeBtn = document.getElementById('analyzeBtn');
    loadingSection = document.getElementById('loadingSection');
    resultsSection = document.getElementById('resultsSection');
    analysisSection = document.getElementById('analysisSection');
    noDataMessage = document.getElementById('noDataMessage');
    
    console.log('DOM Elements initialized:', {
        uploadJdForm: !!uploadJdForm,
        manualJdForm: !!manualJdForm,
        generateJdForm: !!generateJdForm,
        uploadResumesForm: !!uploadResumesForm,
        analyzeBtn: !!analyzeBtn,
        loadingSection: !!loadingSection,
        resultsSection: !!resultsSection,
        analysisSection: !!analysisSection,
        noDataMessage: !!noDataMessage
    });
}

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM Content Loaded - Initializing application...');
    initializeDOMElements();
    initializeEventListeners();
    checkForExistingData();
});

// Initialize event listeners
function initializeEventListeners() {
    console.log('Initializing event listeners...');
    
    // JD form submissions
    if (uploadJdForm) {
        uploadJdForm.addEventListener('submit', handleJdUpload);
        console.log('Upload JD form listener attached');
    } else {
        console.log('Upload JD form not found');
    }
    
    if (manualJdForm) {
        manualJdForm.addEventListener('submit', handleManualJd);
        console.log('Manual JD form listener attached');
    } else {
        console.log('Manual JD form not found');
    }
    
    if (generateJdForm) {
        generateJdForm.addEventListener('submit', handleGenerateJd);
        console.log('Generate JD form listener attached');
    } else {
        console.log('Generate JD form not found');
    }
    
    // Resume form submission
    if (uploadResumesForm) {
        uploadResumesForm.addEventListener('submit', handleResumeUpload);
        console.log('Upload Resumes form listener attached');
    } else {
        console.log('Upload Resumes form not found');
    }
    
    // Analysis button
    if (analyzeBtn) {
        analyzeBtn.addEventListener('click', handleAnalysis);
        console.log('Analyze button listener attached');
    } else {
        console.log('Analyze button not found');
    }
    
    // Download CSV button
    const downloadCsvBtn = document.getElementById('downloadCsvBtn');
    if (downloadCsvBtn) {
        downloadCsvBtn.addEventListener('click', handleCsvDownload);
        console.log('Download CSV button listener attached');
    } else {
        console.log('Download CSV button not found');
    }
    
    // File drag and drop
    setupFileDragAndDrop();
    
    // Add backup event listeners using delegation for buttons that might be created dynamically
    document.addEventListener('click', function(e) {
        if (e.target.id === 'analyzeBtn' && !analyzeBtn) {
            console.log('Backup click handler for Analyze button');
            handleAnalysis();
        } else if (e.target.id === 'downloadCsvBtn' && !document.getElementById('downloadCsvBtn')) {
            console.log('Backup click handler for Download CSV button');
            handleCsvDownload();
        }
    });
    
    console.log('Event listeners initialization complete');
}

// Setup file drag and drop
function setupFileDragAndDrop() {
    const fileInputs = document.querySelectorAll('input[type="file"]');
    
    fileInputs.forEach(input => {
        const container = input.closest('.card-body');
        
        container.addEventListener('dragover', (e) => {
            e.preventDefault();
            container.classList.add('file-upload-area', 'dragover');
        });
        
        container.addEventListener('dragleave', (e) => {
            e.preventDefault();
            container.classList.remove('dragover');
        });
        
        container.addEventListener('drop', (e) => {
            e.preventDefault();
            container.classList.remove('dragover');
            
            const files = e.dataTransfer.files;
            input.files = files;
            
            // Trigger change event
            const event = new Event('change', { bubbles: true });
            input.dispatchEvent(event);
        });
    });
}

// Handle JD file upload
async function handleJdUpload(e) {
    console.log('JD Upload form submitted');
    e.preventDefault();
    
    const formData = new FormData();
    const fileInput = document.getElementById('jdFile');
    
    if (!fileInput || !fileInput.files[0]) {
        console.error('No file selected for JD upload');
        showAlert('Please select a file to upload.', 'warning');
        return;
    }
    
    console.log('Selected file:', fileInput.files[0].name, fileInput.files[0].size);
    formData.append('file', fileInput.files[0]);
    
    try {
        showLoading('Uploading job description...');
        console.log('Sending JD upload request...');
        
        const response = await fetch('/api/jd/upload', {
            method: 'POST',
            body: formData
        });
        
        console.log('JD upload response status:', response.status);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const result = await response.json();
        console.log('JD upload result:', result);
        
        if (result.success) {
            currentJdId = result.jd_id;
            console.log('JD uploaded successfully, ID:', currentJdId);
            showAlert('Job description uploaded successfully!', 'success');
            checkAnalysisReadiness();
        } else {
            console.error('JD upload failed:', result.message);
            showAlert(result.message || 'Failed to upload job description.', 'danger');
        }
    } catch (error) {
        console.error('JD upload error:', error);
        showAlert('Error uploading job description: ' + error.message, 'danger');
    } finally {
        hideLoading();
    }
}

// Handle manual JD submission
async function handleManualJd(e) {
    e.preventDefault();
    
    const jdText = document.getElementById('jdText').value.trim();
    
    if (!jdText) {
        showAlert('Please enter job description text.', 'warning');
        return;
    }
    
    try {
        showLoading('Submitting job description...');
        
        const response = await fetch('/api/jd/manual', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ jd_text: jdText })
        });
        
        const result = await response.json();
        
        if (result.success) {
            currentJdId = result.jd_id;
            showAlert('Job description submitted successfully!', 'success');
            checkAnalysisReadiness();
        } else {
            showAlert(result.message || 'Failed to submit job description.', 'danger');
        }
    } catch (error) {
        showAlert('Error submitting job description: ' + error.message, 'danger');
    } finally {
        hideLoading();
    }
}

// Handle JD generation
async function handleGenerateJd(e) {
    e.preventDefault();
    
    const formData = new FormData(generateJdForm);
    const params = {};
    
    // Convert form data to object
    for (let [key, value] of formData.entries()) {
        if (key === 'skills') {
            params[key] = value.split(',').map(s => s.trim()).filter(s => s);
        } else if (key === 'benefits') {
            params[key] = value.split(',').map(s => s.trim()).filter(s => s);
        } else {
            params[key] = value;
        }
    }
    
    try {
        showLoading('Generating job description with AI...');
        
        const response = await fetch('/api/jd/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(params)
        });
        
        const result = await response.json();
        
        if (result.success) {
            currentJdId = result.jd_id;
            showAlert('Job description generated successfully!', 'success');
            
            // Show generated JD in manual tab
            document.getElementById('jdText').value = result.jd_text;
            document.getElementById('manual-tab').click();
            
            checkAnalysisReadiness();
        } else {
            showAlert(result.message || 'Failed to generate job description.', 'danger');
        }
    } catch (error) {
        showAlert('Error generating job description: ' + error.message, 'danger');
    } finally {
        hideLoading();
    }
}

// Handle resume upload
async function handleResumeUpload(e) {
    console.log('Resume Upload form submitted');
    e.preventDefault();
    
    const fileInput = document.getElementById('resumeFiles');
    
    if (!fileInput || !fileInput.files.length) {
        console.error('No resume files selected');
        showAlert('Please select at least one resume file.', 'warning');
        return;
    }
    
    // Debug: Log file information
    console.log(`Selected ${fileInput.files.length} files:`);
    for (let i = 0; i < fileInput.files.length; i++) {
        console.log(`File ${i}: ${fileInput.files[i].name}, size: ${fileInput.files[i].size}`);
    }
    
    const formData = new FormData();
    for (let file of fileInput.files) {
        formData.append('files', file);
    }
    
    try {
        showLoading('Uploading resumes...');
        console.log('Sending resume upload request...');
        
        const response = await fetch('/api/resumes/upload', {
            method: 'POST',
            body: formData
        });
        
        console.log('Resume upload response status:', response.status);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const result = await response.json();
        console.log('Resume upload result:', result);
        
        if (result.success) {
            currentResumes = result.uploaded_resumes;
            console.log('Resumes uploaded successfully, count:', currentResumes.length);
            showAlert(result.message, 'success');
            displayUploadedResumes(result.uploaded_resumes);
            checkAnalysisReadiness();
        } else {
            console.error('Resume upload failed:', result.message);
            showAlert(result.message || 'Failed to upload resumes.', 'danger');
        }
    } catch (error) {
        console.error('Resume upload error:', error);
        showAlert('Error uploading resumes: ' + error.message, 'danger');
    } finally {
        hideLoading();
    }
}

// Display uploaded resumes
function displayUploadedResumes(resumes) {
    const container = document.getElementById('uploadedResumes');
    const list = document.getElementById('resumesList');
    
    if (resumes.length === 0) {
        container.style.display = 'none';
        return;
    }
    
    list.innerHTML = '';
    
    resumes.forEach(resume => {
        const item = document.createElement('div');
        item.className = 'list-group-item';
        item.innerHTML = `
            <div class="d-flex justify-content-between align-items-center">
                <div>
                    <h6 class="mb-1">${resume.filename}</h6>
                    <small class="text-muted">
                        ${resume.candidate_name || 'Unknown Candidate'} • 
                        ${(resume.file_size / 1024).toFixed(1)} KB • 
                        ${resume.word_count} words
                    </small>
                </div>
                <div>
                    <span class="badge bg-primary">${resume.resume_id.substring(0, 8)}</span>
                </div>
            </div>
        `;
        list.appendChild(item);
    });
    
    container.style.display = 'block';
}

// Check if analysis is ready
function checkAnalysisReadiness() {
    if (currentJdId && currentResumes.length > 0) {
        analysisSection.style.display = 'block';
        noDataMessage.style.display = 'none';
    } else {
        analysisSection.style.display = 'none';
        noDataMessage.style.display = 'block';
    }
}

// Handle analysis
async function handleAnalysis() {
    console.log('Analysis button clicked');
    console.log('Current state:', { currentJdId, resumeCount: currentResumes.length });
    
    if (!currentJdId || currentResumes.length === 0) {
        console.log('Missing requirements - JD or resumes not uploaded');
        showAlert('Please upload a job description and at least one resume.', 'warning');
        return;
    }
    
    const resumeIds = currentResumes.map(r => r.resume_id);
    console.log('Starting analysis with:', { jd_id: currentJdId, resume_ids: resumeIds });
    
    try {
        showLoading('Analyzing candidates...');
        if (analysisSection) {
            analysisSection.style.display = 'none';
        }
        
        console.log('Sending analysis request...');
        const response = await fetch('/api/match/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                jd_id: currentJdId,
                resume_ids: resumeIds
            })
        });
        
        console.log('Analysis response status:', response.status);
        const result = await response.json();
        console.log('Analysis result:', result);
        
        if (result.success) {
            currentSessionId = result.session_id;
            currentResults = result.results;
            
            // Store session ID in localStorage for persistence
            try {
                localStorage.setItem('lastSessionId', result.session_id);
                localStorage.setItem('lastSessionTime', new Date().toISOString());
                console.log('Session ID saved to localStorage:', result.session_id);
            } catch (e) {
                console.warn('Could not save session to localStorage:', e);
            }
            
            showAlert('Analysis completed successfully!', 'success');
            displayResults(result);
        } else {
            console.error('Analysis failed:', result.message);
            showAlert(result.message || 'Failed to analyze candidates.', 'danger');
        }
    } catch (error) {
        console.error('Analysis error:', error);
        showAlert('Error analyzing candidates: ' + error.message, 'danger');
    } finally {
        hideLoading();
    }
}

// Display results
function displayResults(result) {
    const container = document.getElementById('resultsContent');
    
    let html = `
        <div class="alert alert-success alert-dismissible fade show" role="alert">
            <i class="fas fa-check-circle me-2"></i>
            <strong>Analysis Complete!</strong> Session ID: <code>${currentSessionId}</code>
            <br><small>CSV download is now available. Results will be lost if the server restarts.</small>
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
        
        <div class="row mb-3">
            <div class="col-md-3">
                <div class="card bg-primary text-white">
                    <div class="card-body text-center">
                        <h4>${result.total_candidates}</h4>
                        <p class="mb-0">Total Candidates</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card bg-success text-white">
                    <div class="card-body text-center">
                        <h4>${result.results.filter(r => r.email_type === 'interview').length}</h4>
                        <p class="mb-0">Interview Ready</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card bg-warning text-white">
                    <div class="card-body text-center">
                        <h4>${Math.round(result.results.reduce((sum, r) => sum + r.match_score, 0) / result.results.length)}</h4>
                        <p class="mb-0">Average Score</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card bg-info text-white">
                    <div class="card-body text-center">
                        <h4>${result.top_candidate ? result.top_candidate.match_score : 0}</h4>
                        <p class="mb-0">Top Score</p>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="table-responsive">
            <table class="table table-hover">
                <thead class="table-dark">
                    <tr>
                        <th>Rank</th>
                        <th>Name</th>
                        <th>Score</th>
                        <th>Missing Skills</th>
                        <th>Email Type</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
    `;
    
    result.results.forEach(candidate => {
        const scoreClass = getScoreClass(candidate.match_score);
        const emailTypeClass = candidate.email_type === 'interview' ? 'success' : 'secondary';
        
        html += `
            <tr>
                <td><span class="badge bg-primary">${candidate.rank}</span></td>
                <td>${candidate.candidate_name}</td>
                <td>
                    <div class="progress" style="height: 20px;">
                        <div class="progress-bar ${scoreClass}" style="width: ${candidate.match_score}%">
                            ${candidate.match_score}%
                        </div>
                    </div>
                </td>
                <td>
                    <small>${candidate.missing_skills.slice(0, 3).join(', ')}${candidate.missing_skills.length > 3 ? '...' : ''}</small>
                </td>
                <td><span class="badge bg-${emailTypeClass}">${candidate.email_type}</span></td>
                <td>
                    <div class="btn-group" role="group">
                        <button class="btn btn-sm btn-outline-primary" onclick="viewCandidateDetails('${candidate.resume_id}')" title="View Details">
                            <i class="fas fa-eye"></i>
                        </button>
                        <button class="btn btn-sm btn-outline-success" onclick="generateInterviewEmail('${candidate.resume_id}')" title="Generate Interview Email">
                            <i class="fas fa-handshake"></i>
                        </button>
                        <button class="btn btn-sm btn-outline-danger" onclick="generateRejectionEmail('${candidate.resume_id}')" title="Generate Rejection Email">
                            <i class="fas fa-times-circle"></i>
                        </button>
                    </div>
                </td>
            </tr>
        `;
    });
    
    html += `
                </tbody>
            </table>
        </div>
    `;
    
    container.innerHTML = html;
    resultsSection.style.display = 'block';
}

// Get score class for styling
function getScoreClass(score) {
    if (score >= 80) return 'bg-success';
    if (score >= 60) return 'bg-warning';
    return 'bg-danger';
}

// View candidate details
function viewCandidateDetails(resumeId) {
    const candidate = currentResults.find(r => r.resume_id === resumeId);
    if (!candidate) return;
    
    // Create or get the modal element
    let modalElement = document.getElementById('candidateModal');
    if (!modalElement) {
        // Create the modal if it doesn't exist
        const modalHtml = `
            <div class="modal fade" id="candidateModal" tabindex="-1" aria-labelledby="candidateModalLabel" aria-hidden="true">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title" id="candidateModalTitle">Candidate Details</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                        </div>
                        <div class="modal-body" id="candidateModalBody">
                            <!-- Content will be populated here -->
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                            <button type="button" class="btn btn-primary" id="copyEmailBtn">
                                <i class="fas fa-copy me-1"></i>
                                Copy Email
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        document.body.insertAdjacentHTML('beforeend', modalHtml);
        modalElement = document.getElementById('candidateModal');
    }
    
    const title = document.getElementById('candidateModalTitle');
    const body = document.getElementById('candidateModalBody');
    
    title.textContent = `${candidate.candidate_name} - Details`;
    
    body.innerHTML = `
        <div class="row">
            <div class="col-md-6">
                <h6>Match Score</h6>
                <div class="progress mb-3">
                    <div class="progress-bar ${getScoreClass(candidate.match_score)}" style="width: ${candidate.match_score}%">
                        ${candidate.match_score}%
                    </div>
                </div>
                
                <h6>Strengths</h6>
                <ul class="list-unstyled">
                    ${candidate.strengths.map(s => `<li><i class="fas fa-check text-success me-2"></i>${s}</li>`).join('')}
                </ul>
                
                <h6>Areas for Improvement</h6>
                <ul class="list-unstyled">
                    ${candidate.weaknesses.map(w => `<li><i class="fas fa-times text-danger me-2"></i>${w}</li>`).join('')}
                </ul>
            </div>
            <div class="col-md-6">
                <h6>Missing Skills</h6>
                <div class="mb-3">
                    ${candidate.missing_skills.map(skill => `<span class="badge bg-warning me-1 mb-1">${skill}</span>`).join('')}
                </div>
                
                <h6>Overall Remarks</h6>
                <p class="text-muted">${candidate.overall_remarks}</p>
                
                <h6>Email Content</h6>
                <div class="border p-3 bg-light">
                    <pre style="white-space: pre-wrap; font-size: 0.9rem;">${candidate.email_content}</pre>
                </div>
            </div>
        </div>
    `;
    
    // Store email content for copying
    window.currentCandidateEmail = candidate.email_content;
    
    // Add copy functionality
    const copyBtn = document.getElementById('copyEmailBtn');
    if (copyBtn) {
        copyBtn.onclick = function() {
            if (window.currentCandidateEmail) {
                copyEmailToClipboard(window.currentCandidateEmail);
            }
        };
    }
    
    // Show the modal using Bootstrap 5
    const modal = new bootstrap.Modal(modalElement, {
        backdrop: true,
        keyboard: true,
        focus: true
    });
    modal.show();
}

// Handle CSV download
async function handleCsvDownload() {
    console.log('CSV Download button clicked');
    console.log('Current session ID:', currentSessionId);
    
    // Validation 1: Check if session ID exists
    if (!currentSessionId) {
        console.error('CSV Download failed: No session ID');
        showAlert('No analysis results available for download. Please run analysis first.', 'warning');
        return;
    }
    
    console.log(`Starting CSV download for session: ${currentSessionId}`);
    
    try {
        // Show loading indicator
        const downloadBtn = document.getElementById('downloadCsvBtn');
        const originalText = downloadBtn ? downloadBtn.innerHTML : '';
        if (downloadBtn) {
            downloadBtn.disabled = true;
            downloadBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Downloading...';
        }
        
        // First, debug the session to see what data we have
        console.log('Checking session data...');
        const debugResponse = await fetch(`/api/export/debug/${currentSessionId}`);
        const debugData = await debugResponse.json();
        console.log('Session debug info:', debugData);
        
        if (!debugData.success) {
            console.error('Session validation failed:', debugData);
            
            // Show helpful message based on available sessions
            if (debugData.total_sessions === 0) {
                showAlert(
                    'Session not found. The server may have been restarted. Please run the analysis again to generate new results.', 
                    'warning'
                );
            } else {
                showAlert(
                    `Session error: ${debugData.message || 'Session not found'}. Available sessions: ${debugData.total_sessions}`, 
                    'danger'
                );
            }
            
            // Clear the invalid session ID
            currentSessionId = null;
            currentResults = null;
            
            if (downloadBtn) {
                downloadBtn.disabled = false;
                downloadBtn.innerHTML = originalText;
            }
            return;
        }
        
        // Validation 2: Check session status
        if (debugData.status !== 'completed') {
            showAlert(`Analysis not completed. Current status: ${debugData.status}`, 'warning');
            if (downloadBtn) {
                downloadBtn.disabled = false;
                downloadBtn.innerHTML = originalText;
            }
            return;
        }
        
        // Validation 3: Check if results exist
        if (debugData.results_count === 0) {
            showAlert('No results available to export.', 'warning');
            if (downloadBtn) {
                downloadBtn.disabled = false;
                downloadBtn.innerHTML = originalText;
            }
            return;
        }
        
        console.log(`Session validated. Downloading ${debugData.results_count} results...`);
        
        // Attempt CSV download
        const response = await fetch(`/api/export/csv/${currentSessionId}`);
        
        if (response.ok) {
            console.log('CSV response received successfully');
            const blob = await response.blob();
            console.log(`CSV blob size: ${blob.size} bytes`);
            
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `recruitment_results_${new Date().toISOString().slice(0, 10)}.csv`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            
            console.log('CSV file downloaded successfully');
            showAlert('CSV file downloaded successfully!', 'success');
        } else {
            // Parse error response
            console.error(`CSV download failed with status: ${response.status}`);
            const errorData = await response.json().catch(() => null);
            const errorMessage = errorData?.detail || errorData?.error || `HTTP ${response.status} error`;
            console.error('Error details:', errorData);
            showAlert(`Failed to download CSV: ${errorMessage}`, 'danger');
        }
        
        // Restore button state
        if (downloadBtn) {
            downloadBtn.disabled = false;
            downloadBtn.innerHTML = originalText;
        }
        
    } catch (error) {
        console.error('CSV download exception:', error);
        showAlert('Error downloading CSV: ' + error.message, 'danger');
        
        // Restore button state
        const downloadBtn = document.getElementById('downloadCsvBtn');
        if (downloadBtn) {
            downloadBtn.disabled = false;
            downloadBtn.innerHTML = '<i class="fas fa-download me-1"></i>Download CSV';
        }
    }
}

// Show loading state
function showLoading(message = 'Loading...') {
    if (loadingSection) {
        loadingSection.style.display = 'block';
        const loadingText = loadingSection.querySelector('h5');
        if (loadingText) {
            loadingText.textContent = message;
        }
    }
}

// Hide loading state
function hideLoading() {
    if (loadingSection) {
        loadingSection.style.display = 'none';
    }
}

// Show alert
function showAlert(message, type = 'info') {
    const alertContainer = document.getElementById('alertContainer') || createAlertContainer();
    
    const alert = document.createElement('div');
    alert.className = `alert alert-${type} alert-dismissible fade show`;
    alert.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    alertContainer.appendChild(alert);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        if (alert.parentNode) {
            alert.remove();
        }
    }, 5000);
}

// Create alert container
function createAlertContainer() {
    const container = document.createElement('div');
    container.id = 'alertContainer';
    container.className = 'position-fixed top-0 end-0 p-3';
    container.style.zIndex = '9999';
    document.body.appendChild(container);
    return container;
}

// Check for existing data on page load
function checkForExistingData() {
    // Check localStorage for last session
    try {
        const lastSessionId = localStorage.getItem('lastSessionId');
        const lastSessionTime = localStorage.getItem('lastSessionTime');
        
        if (lastSessionId && lastSessionTime) {
            const sessionTime = new Date(lastSessionTime);
            const hoursSince = (new Date() - sessionTime) / (1000 * 60 * 60);
            
            console.log(`Found previous session: ${lastSessionId} (${hoursSince.toFixed(1)} hours ago)`);
            
            // Only suggest if less than 24 hours old
            if (hoursSince < 24) {
                console.log('Previous session might still be available');
                // Don't auto-load, but keep it for reference
            } else {
                console.log('Previous session is too old, clearing');
                localStorage.removeItem('lastSessionId');
                localStorage.removeItem('lastSessionTime');
            }
        }
    } catch (e) {
        console.warn('Could not check localStorage:', e);
    }
}

// Copy email to clipboard
function copyEmailToClipboard(emailContent) {
    navigator.clipboard.writeText(emailContent).then(() => {
        showAlert('Email copied to clipboard!', 'success');
    }).catch(() => {
        showAlert('Failed to copy email to clipboard.', 'danger');
    });
}

// Generate interview email for a candidate
async function generateInterviewEmail(candidateId) {
    console.log('Generating interview email for candidate:', candidateId);
    console.log('Current session ID:', currentSessionId);
    console.log('Current results:', currentResults);
    
    if (!currentSessionId) {
        showAlert('No analysis session available. Please run analysis first.', 'warning');
        return;
    }
    
    if (!candidateId) {
        showAlert('Invalid candidate ID.', 'warning');
        return;
    }
    
    // Check if candidate exists in current results
    const candidate = currentResults ? currentResults.find(r => r.resume_id === candidateId) : null;
    if (!candidate) {
        console.error('Candidate not found in current results:', candidateId);
        showAlert('Candidate not found in current analysis results.', 'warning');
        return;
    }
    
    try {
        // Show loading indicator
        showAlert('Generating personalized interview email...', 'info');
        
        const url = `/api/export/emails/${currentSessionId}/${candidateId}/interview`;
        console.log('Making request to:', url);
        
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        console.log('Response status:', response.status);
        console.log('Response headers:', response.headers);
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error('HTTP Error:', response.status, errorText);
            showAlert(`Server error: ${response.status} - ${errorText}`, 'danger');
            return;
        }
        
        const result = await response.json();
        console.log('Response result:', result);
        
        if (result.success) {
            console.log('Interview email generated successfully');
            showEmailModal('Interview Email', result.candidate_name, result.email_content, 'interview');
            showAlert('Interview email generated successfully!', 'success');
        } else {
            console.error('Failed to generate interview email:', result.message);
            showAlert(result.message || 'Failed to generate interview email.', 'danger');
        }
    } catch (error) {
        console.error('Error generating interview email:', error);
        showAlert('Error generating interview email: ' + error.message, 'danger');
    }
}

// Generate rejection email for a candidate
async function generateRejectionEmail(candidateId) {
    console.log('Generating rejection email for candidate:', candidateId);
    console.log('Current session ID:', currentSessionId);
    console.log('Current results:', currentResults);
    
    if (!currentSessionId) {
        showAlert('No analysis session available. Please run analysis first.', 'warning');
        return;
    }
    
    if (!candidateId) {
        showAlert('Invalid candidate ID.', 'warning');
        return;
    }
    
    // Check if candidate exists in current results
    const candidate = currentResults ? currentResults.find(r => r.resume_id === candidateId) : null;
    if (!candidate) {
        console.error('Candidate not found in current results:', candidateId);
        showAlert('Candidate not found in current analysis results.', 'warning');
        return;
    }
    
    try {
        // Show loading indicator
        showAlert('Generating personalized rejection email...', 'info');
        
        const url = `/api/export/emails/${currentSessionId}/${candidateId}/rejection`;
        console.log('Making request to:', url);
        
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        console.log('Response status:', response.status);
        console.log('Response headers:', response.headers);
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error('HTTP Error:', response.status, errorText);
            showAlert(`Server error: ${response.status} - ${errorText}`, 'danger');
            return;
        }
        
        const result = await response.json();
        console.log('Response result:', result);
        
        if (result.success) {
            console.log('Rejection email generated successfully');
            showEmailModal('Rejection Email', result.candidate_name, result.email_content, 'rejection');
            showAlert('Rejection email generated successfully!', 'success');
        } else {
            console.error('Failed to generate rejection email:', result.message);
            showAlert(result.message || 'Failed to generate rejection email.', 'danger');
        }
    } catch (error) {
        console.error('Error generating rejection email:', error);
        showAlert('Error generating rejection email: ' + error.message, 'danger');
    }
}

// Show email in a modal dialog
function showEmailModal(title, candidateName, emailContent, emailType) {
    // Create modal HTML if it doesn't exist
    let emailModal = document.getElementById('emailModal');
    
    if (!emailModal) {
        const modalHtml = `
            <div class="modal fade" id="emailModal" tabindex="-1" aria-labelledby="emailModalLabel" aria-hidden="true">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title" id="emailModalTitle"></h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                        </div>
                        <div class="modal-body">
                            <div class="mb-3">
                                <strong>Candidate:</strong> <span id="emailModalCandidate"></span>
                            </div>
                            <div class="border p-3 bg-light" style="max-height: 400px; overflow-y: auto;">
                                <pre id="emailModalContent" style="white-space: pre-wrap; font-family: inherit; margin: 0;"></pre>
                            </div>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                            <button type="button" class="btn btn-primary" id="copyEmailFromModalBtn">
                                <i class="fas fa-copy me-1"></i>
                                Copy Email
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        document.body.insertAdjacentHTML('beforeend', modalHtml);
        emailModal = document.getElementById('emailModal');
    }
    
    // Set modal content
    document.getElementById('emailModalTitle').textContent = `${title} - ${candidateName}`;
    document.getElementById('emailModalCandidate').textContent = candidateName;
    document.getElementById('emailModalContent').textContent = emailContent;
    
    // Store current email content for copying
    window.currentEmailContent = emailContent;
    
    // Add copy functionality
    const copyBtn = document.getElementById('copyEmailFromModalBtn');
    if (copyBtn) {
        copyBtn.onclick = function() {
            if (window.currentEmailContent) {
                copyEmailToClipboard(window.currentEmailContent);
            }
        };
    }
    
    // Show modal using Bootstrap 5
    const modal = new bootstrap.Modal(emailModal, {
        backdrop: true,
        keyboard: true,
        focus: true
    });
    modal.show();
}

// Copy email content from modal
function copyEmailFromModal() {
    if (window.currentEmailContent) {
        copyEmailToClipboard(window.currentEmailContent);
    }
}

// Results page specific functions
function loadResults() {
    // This function would be called on the results page
    // to load and display results from a session
    const urlParams = new URLSearchParams(window.location.search);
    const sessionId = urlParams.get('session_id');
    
    if (sessionId) {
        loadSessionResults(sessionId);
    } else {
        showNoResultsMessage();
    }
}

async function loadSessionResults(sessionId) {
    try {
        const response = await fetch(`/api/match/results/${sessionId}`);
        const result = await response.json();
        
        if (result.success) {
            currentSessionId = sessionId;
            currentResults = result.results;
            displayResultsPage(result);
        } else {
            showNoResultsMessage();
        }
    } catch (error) {
        console.error('Error loading results:', error);
        showNoResultsMessage();
    }
}

function displayResultsPage(result) {
    // Update summary cards
    document.getElementById('totalCandidates').textContent = result.total_candidates;
    document.getElementById('interviewCandidates').textContent = result.results.filter(r => r.email_type === 'interview').length;
    document.getElementById('averageScore').textContent = Math.round(result.results.reduce((sum, r) => sum + r.match_score, 0) / result.results.length);
    document.getElementById('topScore').textContent = result.top_candidate ? result.top_candidate.match_score : 0;
    
    // Populate results table
    const tbody = document.getElementById('resultsTableBody');
    tbody.innerHTML = '';
    
    result.results.forEach(candidate => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td><span class="badge bg-primary">${candidate.rank}</span></td>
            <td>${candidate.candidate_name}</td>
            <td>
                <div class="progress" style="height: 20px;">
                    <div class="progress-bar ${getScoreClass(candidate.match_score)}" style="width: ${candidate.match_score}%">
                        ${candidate.match_score}%
                    </div>
                </div>
            </td>
            <td><small>${candidate.missing_skills.slice(0, 3).join(', ')}${candidate.missing_skills.length > 3 ? '...' : ''}</small></td>
            <td><small>${candidate.overall_remarks}</small></td>
            <td><span class="badge bg-${candidate.email_type === 'interview' ? 'success' : 'secondary'}">${candidate.email_type}</span></td>
            <td>
                <div class="btn-group" role="group">
                    <button class="btn btn-sm btn-outline-primary" onclick="viewCandidateDetails('${candidate.resume_id}')" title="View Details">
                        <i class="fas fa-eye"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-success" onclick="generateInterviewEmail('${candidate.resume_id}')" title="Generate Interview Email">
                        <i class="fas fa-handshake"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-danger" onclick="generateRejectionEmail('${candidate.resume_id}')" title="Generate Rejection Email">
                        <i class="fas fa-times-circle"></i>
                    </button>
                </div>
            </td>
        `;
        tbody.appendChild(row);
    });
}

function showNoResultsMessage() {
    document.getElementById('noResultsMessage').style.display = 'block';
    document.querySelector('.container .row:not(#noResultsMessage)').style.display = 'none';
}

// Debug function to test button functionality
function testButtonFunctionality() {
    console.log('=== BUTTON FUNCTIONALITY TEST ===');
    
    const buttons = [
        { id: 'analyzeBtn', name: 'Analyze Button' },
        { id: 'downloadCsvBtn', name: 'Download CSV Button' }
    ];
    
    buttons.forEach(button => {
        const element = document.getElementById(button.id);
        if (element) {
            console.log(`✓ ${button.name} found:`, element);
            console.log(`  - Disabled: ${element.disabled}`);
            console.log(`  - Display: ${window.getComputedStyle(element).display}`);
            console.log(`  - Visibility: ${window.getComputedStyle(element).visibility}`);
            
            // Check if it has event listeners
            const listeners = getEventListeners ? getEventListeners(element) : 'Cannot check listeners';
            console.log(`  - Event Listeners: ${typeof listeners === 'object' ? Object.keys(listeners) : listeners}`);
        } else {
            console.log(`✗ ${button.name} NOT FOUND`);
        }
    });
    
    console.log('Current Application State:');
    console.log(`  - JD ID: ${currentJdId}`);
    console.log(`  - Resumes: ${currentResumes.length}`);
    console.log(`  - Session ID: ${currentSessionId}`);
    console.log(`  - Analysis ready: ${currentJdId && currentResumes.length > 0}`);
    
    console.log('=== END TEST ===');
}

// Make test function globally available for debugging
window.testButtonFunctionality = testButtonFunctionality;

// Add global error handler for unhandled promise rejections
window.addEventListener('unhandledrejection', function(event) {
    console.error('Unhandled promise rejection:', event.reason);
    showAlert('An unexpected error occurred. Please try again.', 'danger');
});

// Add global error handler for JavaScript errors
window.addEventListener('error', function(event) {
    console.error('JavaScript error:', event.error);
    console.error('Error details:', {
        message: event.message,
        filename: event.filename,
        lineno: event.lineno,
        colno: event.colno
    });
});

// Network connectivity check
function checkNetworkConnectivity() {
    return navigator.onLine && fetch('/health', { 
        method: 'HEAD',
        cache: 'no-cache'
    }).then(() => true).catch(() => false);
}

// Enhanced alert function with network checking
const originalShowAlert = showAlert;
showAlert = function(message, type = 'info') {
    // Log all alerts for debugging
    console.log(`Alert [${type}]:`, message);
    
    // Check network if it's an error
    if (type === 'danger' && navigator.onLine === false) {
        message = 'Network connection lost. ' + message;
    }
    
    return originalShowAlert(message, type);
};
