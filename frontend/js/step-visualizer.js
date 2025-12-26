/**
 * Step Visualizer
 * Handles step-by-step algorithm visualization
 */

class StepVisualizer {
    constructor() {
        this.steps = [];
        this.currentStepIndex = 0;
        this.isPlaying = false;
        this.playInterval = null;
        this.playSpeed = 2000; // milliseconds
        this.treeData = null;
        this.initializeEventListeners();
    }

    initializeEventListeners() {
        const stepFirst = document.getElementById('stepFirst');
        const stepPrev = document.getElementById('stepPrev');
        const stepPlay = document.getElementById('stepPlay');
        const stepNext = document.getElementById('stepNext');
        const stepLast = document.getElementById('stepLast');

        if (stepFirst) {
            stepFirst.addEventListener('click', () => this.goToFirstStep());
        }

        if (stepPrev) {
            stepPrev.addEventListener('click', () => this.previousStep());
        }

        if (stepPlay) {
            stepPlay.addEventListener('click', () => this.togglePlay());
        }

        if (stepNext) {
            stepNext.addEventListener('click', () => this.nextStep());
        }

        if (stepLast) {
            stepLast.addEventListener('click', () => this.goToLastStep());
        }
    }

    loadSteps(steps, treeData) {
        console.log('loadSteps called with:', steps, 'Total steps:', steps ? steps.length : 0);
        this.steps = steps || [];
        this.treeData = treeData;
        this.currentStepIndex = 0;

        // Initialize step-by-step tree visualizer
        if (!this.stepTreeVisualizer) {
            this.stepTreeVisualizer = new TreeVisualizer('stepTreeVisualization');
        }

        if (this.steps.length > 0) {
            console.log('Rendering first step...');
            this.updateStepCounter();
            this.renderStep();
        } else {
            console.warn('No steps to display');
        }
    }

    goToFirstStep() {
        this.currentStepIndex = 0;
        this.stopPlaying();
        this.renderStep();
        this.updateStepCounter();
    }

    previousStep() {
        if (this.currentStepIndex > 0) {
            this.currentStepIndex--;
            this.stopPlaying();
            this.renderStep();
            this.updateStepCounter();
        }
    }

    nextStep() {
        if (this.currentStepIndex < this.steps.length - 1) {
            this.currentStepIndex++;
            this.renderStep();
            this.updateStepCounter();
        } else {
            this.stopPlaying();
        }
    }

    goToLastStep() {
        this.currentStepIndex = this.steps.length - 1;
        this.stopPlaying();
        this.renderStep();
        this.updateStepCounter();
    }

    togglePlay() {
        if (this.isPlaying) {
            this.stopPlaying();
        } else {
            this.startPlaying();
        }
    }

    startPlaying() {
        this.isPlaying = true;
        const playBtn = document.getElementById('stepPlay');
        if (playBtn) {
            playBtn.innerHTML = '<i class="bi bi-pause"></i> Pause';
        }

        this.playInterval = setInterval(() => {
            if (this.currentStepIndex < this.steps.length - 1) {
                this.nextStep();
            } else {
                this.stopPlaying();
            }
        }, this.playSpeed);
    }

    stopPlaying() {
        this.isPlaying = false;
        const playBtn = document.getElementById('stepPlay');
        if (playBtn) {
            playBtn.innerHTML = '<i class="bi bi-play"></i> Play';
        }

        if (this.playInterval) {
            clearInterval(this.playInterval);
            this.playInterval = null;
        }
    }

    updateStepCounter() {
        const counter = document.getElementById('stepCounter');
        if (counter) {
            counter.textContent = `Step ${this.currentStepIndex + 1} / ${this.steps.length}`;
        }
    }

    renderStep() {
        if (this.steps.length === 0) {
            console.warn('No steps to render');
            return;
        }

        const step = this.steps[this.currentStepIndex];
        console.log('Rendering step:', this.currentStepIndex, step);

        // Render description
        this.renderDescription(step);

        // Render calculations
        this.renderCalculations(step);

        // Render progressive tree
        this.renderProgressiveTree(step);
    }

    renderDescription(step) {
        const descriptionDiv = document.getElementById('stepDescription');
        if (!descriptionDiv) {
            console.error('stepDescription element not found');
            return;
        }

        let html = `<h6 class="text-primary mb-3">Step ${step.step_number}: ${this.getActionTitle(step.action)}</h6>`;
        html += `<p>${step.description}</p>`;

        descriptionDiv.innerHTML = html;
        console.log('Description rendered');
    }

    getActionTitle(action) {
        const titles = {
            'calculate_entropy': 'Calculate Entropy',
            'calculate_information_gain': 'Calculate Information Gain',
            'calculate_gain_ratio': 'Calculate Gain Ratio',
            'select_best_attribute': 'Select Best Attribute',
            'create_node': 'Create Node',
            'create_leaf': 'Create Leaf Node',
            'split_data': 'Split Data',
            'find_threshold': 'Find Best Threshold'
        };

        return titles[action] || action.replace(/_/g, ' ').toUpperCase();
    }

    renderCalculations(step) {
        const calculationsDiv = document.getElementById('stepCalculations');
        if (!calculationsDiv) {
            console.error('stepCalculations element not found');
            return;
        }

        const data = step.data || {};
        console.log('Rendering calculations for step data:', data);

        let html = '';

        // Entropy
        if (data.entropy !== undefined) {
            html += `<div class="mb-2">
                <strong>Entropy:</strong> ${data.entropy.toFixed(4)}
            </div>`;
        }

        // Information Gain table
        if (data.information_gains) {
            html += `<div class="mb-3">
                <strong>Information Gain:</strong>
                <table class="table table-sm table-bordered mt-2">
                    <thead class="table-light">
                        <tr>
                            <th>Attribute</th>
                            <th>IG</th>
                        </tr>
                    </thead>
                    <tbody>`;

            for (const [attr, ig] of Object.entries(data.information_gains)) {
                const isBest = data.best_attribute === attr;
                html += `<tr ${isBest ? 'class="table-success"' : ''}>
                    <td>${attr} ${isBest ? '<i class="bi bi-check-circle-fill text-success"></i>' : ''}</td>
                    <td>${ig.toFixed(4)}</td>
                </tr>`;
            }

            html += `</tbody></table></div>`;
        }

        // Gain Ratio table
        if (data.gain_ratios) {
            html += `<div class="mb-3">
                <strong>Gain Ratio:</strong>
                <table class="table table-sm table-bordered mt-2">
                    <thead class="table-light">
                        <tr>
                            <th>Attribute</th>
                            <th>GR</th>
                        </tr>
                    </thead>
                    <tbody>`;

            for (const [attr, gr] of Object.entries(data.gain_ratios)) {
                const isBest = data.best_attribute === attr;
                html += `<tr ${isBest ? 'class="table-success"' : ''}>
                    <td>${attr} ${isBest ? '<i class="bi bi-check-circle-fill text-success"></i>' : ''}</td>
                    <td>${gr.toFixed(4)}</td>
                </tr>`;
            }

            html += `</tbody></table></div>`;
        }

        // Best attribute
        if (data.best_attribute) {
            html += `<div class="alert alert-success">
                <i class="bi bi-star-fill"></i> <strong>Best Attribute:</strong> ${data.best_attribute}
            </div>`;
        }

        // Threshold (for continuous attributes)
        if (data.threshold !== undefined) {
            html += `<div class="mb-2">
                <strong>Threshold:</strong> ${data.threshold.toFixed(4)}
            </div>`;
        }

        // Class distribution
        if (data.class_distribution) {
            html += `<div class="mb-3">
                <strong>Class Distribution:</strong>
                <ul class="list-unstyled mt-2">`;

            for (const [cls, count] of Object.entries(data.class_distribution)) {
                html += `<li><span class="badge bg-info">${cls}</span>: ${count}</li>`;
            }

            html += `</ul></div>`;
        }

        // Prediction
        if (data.prediction) {
            html += `<div class="alert alert-info">
                <i class="bi bi-info-circle-fill"></i> <strong>Prediction:</strong> ${data.prediction}
            </div>`;
        }

        if (!html) {
            html = '<p class="text-muted">No calculation details available for this step.</p>';
        }

        calculationsDiv.innerHTML = html;
    }

    renderProgressiveTree(step) {
        if (!this.treeData || !this.stepTreeVisualizer) {
            return;
        }

        // Build partial tree based on steps up to current index
        const partialTree = this.buildPartialTree(this.currentStepIndex);

        if (partialTree) {
            // Render the partial tree
            this.stepTreeVisualizer.render(partialTree);
        }
    }

    buildPartialTree(upToStepIndex) {
        // Build tree progressively by tracking node paths
        let partialTree = null;
        const pathStack = []; // Stack of {node, branchValue, depth}
        let pendingBranch = null;

        for (let i = 0; i <= upToStepIndex; i++) {
            const step = this.steps[i];
            const action = step.action;
            const data = step.data || {};
            const depth = data.depth !== undefined ? data.depth : -1;

            // Skip initial steps
            if (action === 'start_algorithm' || action === 'calculate_root_entropy') {
                continue;
            }

            // Create decision node
            if (action === 'select_best_attribute' ||
                action === 'select_best_attribute_continuous' ||
                action === 'select_best_attribute_discrete') {
                const newNode = {
                    attribute: data.best_attribute || data.attribute,
                    is_leaf: false,
                    entropy: data.entropy || 0,
                    information_gain: data.information_gain || 0,
                    gain_ratio: data.gain_ratio || 0,
                    threshold: data.threshold,
                    sample_count: data.samples || 0,
                    depth: depth,
                    branches: {}
                };

                if (depth === 0) {
                    // Root node
                    partialTree = newNode;
                    pathStack.push({node: newNode, depth: 0});
                } else if (pendingBranch) {
                    // Adjust stack to correct depth
                    while (pathStack.length > 0 && pathStack[pathStack.length - 1].depth >= depth) {
                        pathStack.pop();
                    }

                    if (pathStack.length > 0) {
                        const parent = pathStack[pathStack.length - 1].node;
                        parent.branches[pendingBranch] = newNode;
                        pathStack.push({node: newNode, depth: depth});
                    }
                    pendingBranch = null;
                }
            }

            // Track branch creation
            if (action === 'create_branch' ||
                action === 'create_branch_discrete' ||
                action === 'create_branch_continuous') {
                pendingBranch = String(data.value || data.branch_value || '');
            }

            // Create leaf node
            if (action.startsWith('create_leaf')) {
                const leafNode = {
                    prediction: data.prediction,
                    is_leaf: true,
                    entropy: 0,
                    sample_count: data.samples || 0,
                    depth: depth,
                    branches: {}
                };

                if (depth === 0) {
                    // Root is a leaf
                    partialTree = leafNode;
                } else if (pendingBranch) {
                    // Adjust stack to correct depth
                    while (pathStack.length > 0 && pathStack[pathStack.length - 1].depth >= depth) {
                        pathStack.pop();
                    }

                    if (pathStack.length > 0) {
                        const parent = pathStack[pathStack.length - 1].node;
                        parent.branches[pendingBranch] = leafNode;
                    }
                    pendingBranch = null;
                }
            }
        }

        return partialTree;
    }
}

// Create global instance
window.stepVisualizer = new StepVisualizer();
