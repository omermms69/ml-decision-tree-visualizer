/**
 * API Client for Decision Tree Visualizer
 * Handles all communication with the Flask backend
 */

class APIClient {
    constructor(baseURL = 'http://localhost:5000') {
        this.baseURL = baseURL;
    }

    /**
     * Generic fetch wrapper with error handling
     */
    async fetch(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;

        try {
            const response = await fetch(url, {
                ...options,
                headers: {
                    ...options.headers,
                }
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Network response was not ok');
            }

            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    /**
     * Upload CSV file
     * @param {File} file - CSV file to upload
     * @returns {Promise} Response with session_id and data_info
     */
    async uploadFile(file) {
        const formData = new FormData();
        formData.append('file', file);

        return this.fetch('/api/upload', {
            method: 'POST',
            body: formData
        });
    }

    /**
     * Load example dataset
     * @param {string} exampleId - Example dataset identifier
     * @returns {Promise} Response with session_id and data_info
     */
    async loadExample(exampleId) {
        const examplePaths = {
            'weather': 'assets/examples/weather.csv',
            'play-tennis': 'assets/examples/play-tennis.csv',
            'iris': 'assets/examples/iris.csv'
        };

        const path = examplePaths[exampleId];
        if (!path) {
            throw new Error('Invalid example dataset');
        }

        // Fetch the example file from the frontend
        const response = await fetch(path);
        const blob = await response.blob();
        const file = new File([blob], `${exampleId}.csv`, { type: 'text/csv' });

        return this.uploadFile(file);
    }

    /**
     * Get data preview
     * @param {string} sessionId - Session ID
     * @returns {Promise} Preview data
     */
    async getDataPreview(sessionId) {
        return this.fetch('/api/data/preview', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ session_id: sessionId })
        });
    }

    /**
     * Run ID3 algorithm
     * @param {string} sessionId - Session ID
     * @param {string} targetAttribute - Target attribute name
     * @param {number} maxDepth - Maximum tree depth
     * @param {number} minSamplesSplit - Minimum samples to split
     * @returns {Promise} Algorithm results
     */
    async runID3(sessionId, targetAttribute, maxDepth = 10, minSamplesSplit = 2) {
        return this.fetch('/api/algorithm/id3', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                session_id: sessionId,
                target_attribute: targetAttribute,
                max_depth: maxDepth,
                min_samples_split: minSamplesSplit
            })
        });
    }

    /**
     * Run C4.5 algorithm
     * @param {string} sessionId - Session ID
     * @param {string} targetAttribute - Target attribute name
     * @param {number} maxDepth - Maximum tree depth
     * @param {number} minSamplesSplit - Minimum samples to split
     * @returns {Promise} Algorithm results
     */
    async runC45(sessionId, targetAttribute, maxDepth = 10, minSamplesSplit = 2) {
        return this.fetch('/api/algorithm/c45', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                session_id: sessionId,
                target_attribute: targetAttribute,
                max_depth: maxDepth,
                min_samples_split: minSamplesSplit
            })
        });
    }

    /**
     * Get results for a session
     * @param {string} sessionId - Session ID
     * @returns {Promise} Session results
     */
    async getResults(sessionId) {
        return this.fetch(`/api/results/${sessionId}`, {
            method: 'GET'
        });
    }

    /**
     * Get list of example datasets
     * @returns {Promise} List of examples
     */
    async getExamples() {
        return this.fetch('/api/examples', {
            method: 'GET'
        });
    }
}

// Create global API client instance
window.apiClient = new APIClient();
