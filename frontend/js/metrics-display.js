/**
 * Metrics Display
 * Displays tree metrics and statistics
 */

class MetricsDisplay {
    constructor(containerId = 'metricsContent') {
        this.containerId = containerId;
    }

    render(metrics) {
        const container = document.getElementById(this.containerId);
        if (!container) return;

        let html = '';

        // Tree Depth
        if (metrics.depth !== undefined) {
            html += this.createMetricItem('Tree Depth', metrics.depth, 'bi-diagram-3');
        }

        // Number of Nodes
        if (metrics.total_nodes !== undefined) {
            html += this.createMetricItem('Total Nodes', metrics.total_nodes, 'bi-circle');
        }

        // Number of Leaves
        if (metrics.leaf_nodes !== undefined) {
            html += this.createMetricItem('Leaf Nodes', metrics.leaf_nodes, 'bi-circle-fill');
        }

        // Internal Nodes
        if (metrics.internal_nodes !== undefined) {
            html += this.createMetricItem('Internal Nodes', metrics.internal_nodes, 'bi-square');
        }

        container.innerHTML = html;
    }

    createMetricItem(label, value, icon = 'bi-info-circle') {
        return `
            <div class="metric-item">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <i class="bi ${icon} text-primary me-2"></i>
                        <span class="metric-label">${label}</span>
                    </div>
                    <div class="metric-value">${value}</div>
                </div>
            </div>
        `;
    }

    clear() {
        const container = document.getElementById(this.containerId);
        if (container) {
            container.innerHTML = '';
        }
    }
}

// Create global instance
window.metricsDisplay = new MetricsDisplay('metricsContent');
