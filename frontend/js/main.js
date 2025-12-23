/**
 * Main Application File
 * Initializes and coordinates all components
 */

class DecisionTreeApp {
    constructor() {
        this.initialized = false;
    }

    init() {
        if (this.initialized) return;

        console.log('Initializing Decision Tree Visualizer...');

        // Check if all dependencies are loaded
        this.checkDependencies();

        // Initialize components
        this.initializeComponents();

        // Set up global error handling
        this.setupErrorHandling();

        this.initialized = true;
        console.log('Application initialized successfully!');
    }

    checkDependencies() {
        const dependencies = {
            'd3': typeof d3 !== 'undefined',
            'Chart': typeof Chart !== 'undefined',
            'Bootstrap': typeof bootstrap !== 'undefined'
        };

        for (const [name, loaded] of Object.entries(dependencies)) {
            if (!loaded) {
                console.warn(`Warning: ${name} library not loaded`);
            } else {
                console.log(`${name} loaded successfully`);
            }
        }
    }

    initializeComponents() {
        // All components are already initialized as global instances
        // in their respective files:
        // - apiClient (api.js)
        // - dataUploader (data-upload.js)
        // - algorithmController (algorithm-controller.js)
        // - treeVisualizer (tree-visualizer.js)
        // - stepVisualizer (step-visualizer.js)
        // - metricsDisplay (metrics-display.js)

        console.log('All components ready');
    }

    setupErrorHandling() {
        window.addEventListener('error', (event) => {
            console.error('Global error:', event.error);
        });

        window.addEventListener('unhandledrejection', (event) => {
            console.error('Unhandled promise rejection:', event.reason);
        });
    }
}

// Initialize application when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    const app = new DecisionTreeApp();
    app.init();
});

// Make app available globally for debugging
window.dtApp = new DecisionTreeApp();
