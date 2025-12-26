/**
 * Tree Visualizer
 * Renders decision tree using D3.js
 */

class TreeVisualizer {
    constructor(containerId = 'treeVisualization') {
        this.containerId = containerId;
        this.margin = { top: 20, right: 120, bottom: 20, left: 120 };
        this.width = 960 - this.margin.left - this.margin.right;
        this.height = 600 - this.margin.top - this.margin.bottom;
        this.nodeRadius = 30;
        this.svg = null;
        this.tree = null;
        this.root = null;
        this.tooltip = null;
        this.zoom = null;
    }

    render(treeData) {
        // Clear previous visualization
        this.clear();

        // Convert tree data to D3 hierarchy
        const hierarchyData = this.convertToHierarchy(treeData);

        // Create root
        this.root = d3.hierarchy(hierarchyData);

        // Calculate tree layout
        this.tree = d3.tree()
            .size([this.height, this.width])
            .nodeSize([80, 200]);

        this.tree(this.root);

        // Create SVG
        this.createSVG();

        // Create tooltip
        this.createTooltip();

        // Add zoom controls
        this.addZoomControls();

        // Add legend
        this.addLegend();

        // Draw tree
        this.drawTree();
    }

    convertToHierarchy(node) {
        if (!node) return null;

        const hierarchyNode = {
            name: node.attribute || node.prediction || 'Root',
            data: node,
            children: []
        };

        if (node.branches && typeof node.branches === 'object') {
            Object.entries(node.branches).forEach(([branchValue, childNode]) => {
                const child = this.convertToHierarchy(childNode);
                if (child) {
                    child.branchValue = branchValue;
                    hierarchyNode.children.push(child);
                }
            });
        }

        if (hierarchyNode.children.length === 0) {
            delete hierarchyNode.children;
        }

        return hierarchyNode;
    }

    createSVG() {
        const container = document.getElementById(this.containerId);
        container.innerHTML = '';

        const containerWidth = container.clientWidth || 960;
        const containerHeight = container.clientHeight || 600;

        // Create SVG
        const svg = d3.select(`#${this.containerId}`)
            .append('svg')
            .attr('width', containerWidth)
            .attr('height', containerHeight);

        // Calculate tree bounds for proper centering
        const nodes = this.root.descendants();
        let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
        nodes.forEach(d => {
            if (d.x < minX) minX = d.x;
            if (d.x > maxX) maxX = d.x;
            if (d.y < minY) minY = d.y;
            if (d.y > maxY) maxY = d.y;
        });

        // Calculate offsets to center the tree
        const treeWidth = maxY - minY;
        const treeHeight = maxX - minX;
        const offsetX = (containerWidth - treeWidth) / 2 - minY;
        const offsetY = (containerHeight - treeHeight) / 2 - minX;

        // Create main group for zoom/pan with centered transform
        this.svg = svg.append('g')
            .attr('transform', `translate(${offsetX},${offsetY})`);

        // Add zoom behavior to SVG
        const zoom = d3.zoom()
            .scaleExtent([0.1, 3])
            .on('zoom', (event) => {
                this.svg.attr('transform', event.transform);
            });

        svg.call(zoom);
    }

    createTooltip() {
        // Remove existing tooltip
        d3.select('.tree-tooltip').remove();

        this.tooltip = d3.select('body')
            .append('div')
            .attr('class', 'tree-tooltip')
            .style('opacity', 0);
    }

    addZoomControls() {
        const container = d3.select(`#${this.containerId}`);

        const controls = container.append('div')
            .attr('class', 'zoom-controls');

        controls.append('button')
            .attr('class', 'zoom-btn')
            .html('+')
            .on('click', () => {
                const svg = d3.select(`#${this.containerId} svg`);
                svg.transition().call(
                    d3.zoom().scaleBy,
                    1.3
                );
            });

        controls.append('button')
            .attr('class', 'zoom-btn')
            .html('-')
            .on('click', () => {
                const svg = d3.select(`#${this.containerId} svg`);
                svg.transition().call(
                    d3.zoom().scaleBy,
                    0.7
                );
            });

        controls.append('button')
            .attr('class', 'zoom-btn')
            .html('⟲')
            .on('click', () => {
                const svg = d3.select(`#${this.containerId} svg`);
                svg.transition().call(
                    d3.zoom().transform,
                    d3.zoomIdentity
                );
            });
    }

    addLegend() {
        const container = d3.select(`#${this.containerId}`);

        const legend = container.append('div')
            .attr('class', 'tree-legend');

        legend.append('div')
            .attr('class', 'legend-item')
            .html('<div class="legend-circle internal"></div><span>Decision Node</span>');

        legend.append('div')
            .attr('class', 'legend-item')
            .html('<div class="legend-circle leaf"></div><span>Leaf Node (Prediction)</span>');
    }

    drawTree() {
        const nodes = this.root.descendants();
        const links = this.root.links();

        // Draw links
        const link = this.svg.selectAll('.tree-link')
            .data(links)
            .enter()
            .append('path')
            .attr('class', 'tree-link')
            .attr('d', d => {
                return `M${d.source.y},${d.source.x}
                        C${(d.source.y + d.target.y) / 2},${d.source.x}
                         ${(d.source.y + d.target.y) / 2},${d.target.x}
                         ${d.target.y},${d.target.x}`;
            });

        // Draw branch labels
        this.svg.selectAll('.branch-label')
            .data(links)
            .enter()
            .append('text')
            .attr('class', 'branch-label')
            .attr('x', d => (d.source.y + d.target.y) / 2)
            .attr('y', d => (d.source.x + d.target.x) / 2 - 5)
            .text(d => d.target.data.branchValue || '');

        // Draw nodes
        const node = this.svg.selectAll('.tree-node')
            .data(nodes)
            .enter()
            .append('g')
            .attr('class', 'tree-node')
            .attr('transform', d => `translate(${d.y},${d.x})`);

        // Node circles
        node.append('circle')
            .attr('class', d => `node-circle ${d.data.data.is_leaf ? 'leaf' : 'internal'}`)
            .attr('r', this.nodeRadius)
            .on('mouseover', (event, d) => this.showTooltip(event, d))
            .on('mouseout', () => this.hideTooltip());

        // Node text
        node.append('text')
            .attr('class', d => `node-text ${d.data.data.is_leaf ? 'prediction' : 'attribute'}`)
            .attr('dy', '-0.5em')
            .text(d => {
                if (d.data.data.is_leaf) {
                    return d.data.data.prediction || 'Leaf';
                } else {
                    return d.data.data.attribute || 'Root';
                }
            });

        // Node info (entropy/IG)
        node.append('text')
            .attr('class', 'node-info')
            .attr('dy', '1.2em')
            .text(d => {
                const data = d.data.data;
                if (data.entropy !== undefined) {
                    return `E: ${data.entropy.toFixed(3)}`;
                }
                return '';
            });

        node.append('text')
            .attr('class', 'node-info')
            .attr('dy', '2.3em')
            .text(d => {
                const data = d.data.data;
                if (data.information_gain !== undefined && data.information_gain > 0) {
                    return `IG: ${data.information_gain.toFixed(3)}`;
                }
                if (data.gain_ratio !== undefined && data.gain_ratio > 0) {
                    return `GR: ${data.gain_ratio.toFixed(3)}`;
                }
                return '';
            });
    }

    showTooltip(event, d) {
        const data = d.data.data;

        let content = `<div class="tooltip-title">${data.is_leaf ? 'Leaf Node' : 'Decision Node'}</div>`;

        if (data.is_leaf) {
            content += `<div class="tooltip-item">
                <span class="tooltip-label">Prediction:</span>
                <span class="tooltip-value">${data.prediction}</span>
            </div>`;
        } else {
            content += `<div class="tooltip-item">
                <span class="tooltip-label">Attribute:</span>
                <span class="tooltip-value">${data.attribute}</span>
            </div>`;
        }

        if (data.threshold !== null && data.threshold !== undefined) {
            content += `<div class="tooltip-item">
                <span class="tooltip-label">Threshold:</span>
                <span class="tooltip-value">${data.threshold.toFixed(3)}</span>
            </div>`;
        }

        if (data.entropy !== undefined) {
            content += `<div class="tooltip-item">
                <span class="tooltip-label">Entropy:</span>
                <span class="tooltip-value">${data.entropy.toFixed(3)}</span>
            </div>`;
        }

        if (data.information_gain !== undefined && data.information_gain > 0) {
            content += `<div class="tooltip-item">
                <span class="tooltip-label">Information Gain:</span>
                <span class="tooltip-value">${data.information_gain.toFixed(3)}</span>
            </div>`;
        }

        if (data.gain_ratio !== undefined && data.gain_ratio > 0) {
            content += `<div class="tooltip-item">
                <span class="tooltip-label">Gain Ratio:</span>
                <span class="tooltip-value">${data.gain_ratio.toFixed(3)}</span>
            </div>`;
        }

        this.tooltip
            .html(content)
            .style('left', (event.pageX + 10) + 'px')
            .style('top', (event.pageY - 10) + 'px')
            .style('opacity', 1);
    }

    hideTooltip() {
        this.tooltip.style('opacity', 0);
    }

    clear() {
        const container = document.getElementById(this.containerId);
        if (container) {
            container.innerHTML = '';
        }

        d3.select('.tree-tooltip').remove();
    }
}

// Create global instance
window.treeVisualizer = new TreeVisualizer('treeVisualization');
