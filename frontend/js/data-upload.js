/**
 * Data Upload Handler
 * Manages CSV file uploads and data preview
 */

class DataUploader {
    constructor() {
        this.currentSessionId = null;
        this.dataInfo = null;
        this.initializeEventListeners();
    }

    initializeEventListeners() {
        // Load Data button
        const loadDataBtn = document.getElementById('loadDataBtn');
        if (loadDataBtn) {
            loadDataBtn.addEventListener('click', () => this.handleLoadData());
        }

        // File input change
        const csvFileInput = document.getElementById('csvFile');
        if (csvFileInput) {
            csvFileInput.addEventListener('change', () => this.handleFileSelection());
        }

        // Example dataset selection
        const exampleDataset = document.getElementById('exampleDataset');
        if (exampleDataset) {
            exampleDataset.addEventListener('change', () => this.handleExampleSelection());
        }
    }

    handleFileSelection() {
        const csvFileInput = document.getElementById('csvFile');
        const exampleDataset = document.getElementById('exampleDataset');

        if (csvFileInput.files.length > 0) {
            // Clear example selection when file is chosen
            exampleDataset.value = '';
        }
    }

    handleExampleSelection() {
        const csvFileInput = document.getElementById('csvFile');
        const exampleDataset = document.getElementById('exampleDataset');

        if (exampleDataset.value) {
            // Clear file input when example is chosen
            csvFileInput.value = '';
        }
    }

    async handleLoadData() {
        const csvFileInput = document.getElementById('csvFile');
        const exampleDataset = document.getElementById('exampleDataset');

        try {
            this.showLoading(true);

            let response;

            if (csvFileInput.files.length > 0) {
                // Upload user file
                const file = csvFileInput.files[0];
                response = await window.apiClient.uploadFile(file);
            } else if (exampleDataset.value) {
                // Load example dataset
                response = await window.apiClient.loadExample(exampleDataset.value);
            } else {
                throw new Error('Please select a file or example dataset');
            }

            if (response.success) {
                this.currentSessionId = response.session_id;
                this.dataInfo = response.data_info;

                // Show data preview
                await this.loadDataPreview();

                // Populate target attribute dropdown
                this.populateTargetAttributes();

                // Show algorithm card
                this.showAlgorithmCard();

                // Hide welcome card
                document.getElementById('welcomeCard').style.display = 'none';

                this.showSuccess('Data loaded successfully!');
            } else {
                throw new Error(response.error || 'Failed to load data');
            }

        } catch (error) {
            this.showError('Error loading data: ' + error.message);
        } finally {
            this.showLoading(false);
        }
    }

    async loadDataPreview() {
        try {
            const response = await window.apiClient.getDataPreview(this.currentSessionId);

            if (response.success) {
                this.renderDataPreview(response.preview);
            }
        } catch (error) {
            console.error('Error loading preview:', error);
        }
    }

    renderDataPreview(preview) {
        const previewCard = document.getElementById('dataPreviewCard');
        const previewContent = document.getElementById('dataPreviewContent');

        if (!preview || !preview.rows) return;

        // Create table
        let html = '<table class="table table-striped table-hover table-sm">';

        // Header
        html += '<thead><tr>';
        preview.columns.forEach(col => {
            html += `<th>${col}</th>`;
        });
        html += '</tr></thead>';

        // Body
        html += '<tbody>';
        preview.rows.forEach(row => {
            html += '<tr>';
            preview.columns.forEach(col => {
                html += `<td>${row[col]}</td>`;
            });
            html += '</tr>';
        });
        html += '</tbody>';
        html += '</table>';

        html += `<p class="text-muted mt-2"><small>Showing ${preview.rows.length} of ${preview.total_rows} rows</small></p>`;

        previewContent.innerHTML = html;
        previewCard.style.display = 'block';
        previewCard.classList.add('fade-in');
    }

    populateTargetAttributes() {
        const targetSelect = document.getElementById('targetAttribute');

        if (!this.dataInfo || !this.dataInfo.columns) return;

        // Clear existing options
        targetSelect.innerHTML = '<option value="">Select target...</option>';

        // Add columns as options
        this.dataInfo.columns.forEach(col => {
            const option = document.createElement('option');
            option.value = col;
            option.textContent = col;
            targetSelect.appendChild(option);
        });

        // Auto-select last column (common convention)
        if (this.dataInfo.columns.length > 0) {
            targetSelect.value = this.dataInfo.columns[this.dataInfo.columns.length - 1];
        }
    }

    showAlgorithmCard() {
        const algorithmCard = document.getElementById('algorithmCard');
        algorithmCard.style.display = 'block';
        algorithmCard.classList.add('fade-in');
    }

    showLoading(show) {
        const overlay = document.getElementById('loadingOverlay');
        overlay.style.display = show ? 'flex' : 'none';
    }

    showSuccess(message) {
        // You can implement a toast notification here
        console.log('Success:', message);
    }

    showError(message) {
        alert(message);
        console.error('Error:', message);
    }

    getSessionId() {
        return this.currentSessionId;
    }

    getDataInfo() {
        return this.dataInfo;
    }
}

// Create global instance
window.dataUploader = new DataUploader();
