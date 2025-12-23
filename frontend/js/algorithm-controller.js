/**
 * Algorithm Controller
 * Handles algorithm execution and result management
 */

class AlgorithmController {
    constructor() {
        this.currentResults = null;
        this.initializeEventListeners();
        this.initializeRangeSliders();
    }

    initializeEventListeners() {
        // Run Algorithm button
        const runBtn = document.getElementById('runAlgorithmBtn');
        if (runBtn) {
            runBtn.addEventListener('click', () => this.handleRunAlgorithm());
        }
    }

    initializeRangeSliders() {
        // Max Depth slider
        const maxDepthSlider = document.getElementById('maxDepth');
        const maxDepthValue = document.getElementById('maxDepthValue');

        if (maxDepthSlider && maxDepthValue) {
            maxDepthSlider.addEventListener('input', (e) => {
                maxDepthValue.textContent = e.target.value;
            });
        }

        // Min Samples slider
        const minSamplesSlider = document.getElementById('minSamples');
        const minSamplesValue = document.getElementById('minSamplesValue');

        if (minSamplesSlider && minSamplesValue) {
            minSamplesSlider.addEventListener('input', (e) => {
                minSamplesValue.textContent = e.target.value;
            });
        }
    }

    async handleRunAlgorithm() {
        const sessionId = window.dataUploader.getSessionId();

        if (!sessionId) {
            this.showError('Please load data first');
            return;
        }

        // Get parameters
        const targetAttribute = document.getElementById('targetAttribute').value;
        if (!targetAttribute) {
            this.showError('Please select a target attribute');
            return;
        }

        const algorithm = document.querySelector('input[name="algorithm"]:checked').value;
        const maxDepth = parseInt(document.getElementById('maxDepth').value);
        const minSamples = parseInt(document.getElementById('minSamples').value);

        try {
            this.showLoading(true);

            let response;

            // Run selected algorithm
            if (algorithm === 'id3') {
                response = await window.apiClient.runID3(sessionId, targetAttribute, maxDepth, minSamples);
            } else if (algorithm === 'c45') {
                response = await window.apiClient.runC45(sessionId, targetAttribute, maxDepth, minSamples);
            }

            if (response.success) {
                this.currentResults = response;

                console.log('Algorithm response:', response);

                // Display results
                this.displayResults(response);

                this.showSuccess('Algorithm executed successfully!');
            } else {
                throw new Error(response.error || 'Algorithm execution failed');
            }

        } catch (error) {
            this.showError('Error running algorithm: ' + error.message);
        } finally {
            this.showLoading(false);
        }
    }

    displayResults(results) {
        console.log('displayResults called with:', results);

        // Hide welcome card
        const welcomeCard = document.getElementById('welcomeCard');
        if (welcomeCard) {
            welcomeCard.style.display = 'none';
        }

        // Show visualization card
        const visualizationCard = document.getElementById('visualizationCard');
        if (visualizationCard) {
            visualizationCard.style.display = 'block';
            visualizationCard.classList.add('fade-in');
            console.log('Visualization card shown');
        }

        // Display tree visualization
        if (results.tree && window.treeVisualizer) {
            console.log('Rendering tree...');
            try {
                treeVisualizer.render(results.tree);
                console.log('Tree rendered successfully');
            } catch (error) {
                console.error('Error rendering tree:', error);
            }
        } else {
            console.warn('Tree or treeVisualizer not available', {
                hasTree: !!results.tree,
                hasVisualizer: !!window.treeVisualizer
            });
        }

        // Display metrics
        if (results.metrics && window.metricsDisplay) {
            console.log('Rendering metrics...');
            metricsDisplay.render(results.metrics);

            // Show metrics card
            const metricsCard = document.getElementById('metricsCard');
            if (metricsCard) {
                metricsCard.style.display = 'block';
                metricsCard.classList.add('fade-in');
            }
        }

        // Initialize step visualizer
        if (results.steps && window.stepVisualizer) {
            console.log('Loading steps...');
            stepVisualizer.loadSteps(results.steps, results.tree);
        }
    }

    showLoading(show) {
        const overlay = document.getElementById('loadingOverlay');
        if (overlay) {
            overlay.style.display = show ? 'flex' : 'none';
        }
    }

    showSuccess(message) {
        console.log('Success:', message);
    }

    showError(message) {
        alert(message);
        console.error('Error:', message);
    }

    getResults() {
        return this.currentResults;
    }
}

// Create global instance
window.algorithmController = new AlgorithmController();
