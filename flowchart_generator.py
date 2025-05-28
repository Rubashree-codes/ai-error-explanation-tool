import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import tempfile
import os
import json
from app import app

def generate_visual_flowchart(flowchart_data, format_type='png'):
    """
    Generate a visual flowchart from flowchart data and save as image
    """
    try:
        steps = flowchart_data.get('steps', [])
        if not steps:
            app.logger.error("No steps found in flowchart data")
            return None
        
        # Create figure and axis
        fig, ax = plt.subplots(1, 1, figsize=(12, max(8, len(steps) * 1.5)))
        ax.set_xlim(0, 10)
        ax.set_ylim(0, len(steps) + 2)
        ax.axis('off')
        
        # Define colors for different node types
        colors = {
            'start': '#4CAF50',      # Green
            'end': '#F44336',        # Red
            'process': '#2196F3',    # Blue
            'decision': '#FF9800',   # Orange
            'function': '#9C27B0',   # Purple
            'loop': '#00BCD4',       # Cyan
            'error': '#FF5722'       # Deep Orange
        }
        
        # Define box styles for different node types
        box_styles = {
            'start': 'round,pad=0.3',
            'end': 'round,pad=0.3',
            'process': 'square,pad=0.3',
            'decision': 'sawtooth,pad=0.3',
            'function': 'round,pad=0.3',
            'loop': 'circle,pad=0.3',
            'error': 'square,pad=0.3'
        }
        
        # Calculate positions
        y_positions = list(range(len(steps), 0, -1))
        x_center = 5
        
        # Draw flowchart elements
        for i, step in enumerate(steps):
            y_pos = y_positions[i]
            node_type = step.get('type', 'process')
            description = step.get('description', f"Step {step.get('id', i+1)}")
            
            # Get color and style
            color = colors.get(node_type, colors['process'])
            
            # Create box based on type
            if node_type == 'decision':
                # Diamond shape for decisions
                diamond = patches.RegularPolygon((x_center, y_pos), 4, radius=1.2, 
                                               orientation=3.14159/4, facecolor=color, 
                                               edgecolor='black', alpha=0.8)
                ax.add_patch(diamond)
            elif node_type in ['start', 'end']:
                # Oval shape for start/end
                oval = patches.Ellipse((x_center, y_pos), 3, 0.8, 
                                     facecolor=color, edgecolor='black', alpha=0.8)
                ax.add_patch(oval)
            else:
                # Rectangle for other types
                rect = FancyBboxPatch((x_center-1.5, y_pos-0.4), 3, 0.8,
                                    boxstyle="round,pad=0.1", facecolor=color, 
                                    edgecolor='black', alpha=0.8)
                ax.add_patch(rect)
            
            # Add text
            # Wrap long text
            if len(description) > 25:
                words = description.split()
                lines = []
                current_line = []
                current_length = 0
                
                for word in words:
                    if current_length + len(word) > 25:
                        if current_line:
                            lines.append(' '.join(current_line))
                            current_line = [word]
                            current_length = len(word)
                        else:
                            lines.append(word)
                    else:
                        current_line.append(word)
                        current_length += len(word) + 1
                
                if current_line:
                    lines.append(' '.join(current_line))
                
                text = '\n'.join(lines)
            else:
                text = description
            
            ax.text(x_center, y_pos, text, ha='center', va='center', 
                   fontsize=8, weight='bold', color='white', wrap=True)
            
            # Draw arrows between steps
            if i < len(steps) - 1:
                ax.arrow(x_center, y_pos - 0.5, 0, -0.5, head_width=0.1, 
                        head_length=0.1, fc='black', ec='black')
        
        # Add title
        title = f"Flowchart - {flowchart_data.get('summary', 'Code Analysis')}"
        plt.title(title, fontsize=16, weight='bold', pad=20)
        
        # Save to temporary file
        temp_fd, temp_path = tempfile.mkstemp(suffix=f'.{format_type}')
        os.close(temp_fd)  # Close the file descriptor
        
        # Save the plot
        if format_type.lower() in ['jpg', 'jpeg']:
            plt.savefig(temp_path, format='jpeg', dpi=300, bbox_inches='tight', 
                       facecolor='white', edgecolor='none')
        else:
            plt.savefig(temp_path, format='png', dpi=300, bbox_inches='tight', 
                       facecolor='white', edgecolor='none')
        
        plt.close(fig)  # Close the figure to free memory
        
        return temp_path
        
    except Exception as e:
        app.logger.error(f"Error generating visual flowchart: {e}")
        return None

def create_simple_flowchart(steps, format_type='png'):
    """
    Create a simple vertical flowchart for basic use cases
    """
    try:
        fig, ax = plt.subplots(1, 1, figsize=(8, len(steps) * 1.2))
        ax.set_xlim(0, 6)
        ax.set_ylim(0, len(steps) + 1)
        ax.axis('off')
        
        for i, step in enumerate(steps):
            y_pos = len(steps) - i
            
            # Simple rectangle for each step
            rect = FancyBboxPatch((1, y_pos-0.3), 4, 0.6,
                                boxstyle="round,pad=0.1", facecolor='lightblue', 
                                edgecolor='navy', alpha=0.8)
            ax.add_patch(rect)
            
            # Add step text
            step_text = step if isinstance(step, str) else step.get('description', f'Step {i+1}')
            ax.text(3, y_pos, step_text, ha='center', va='center', 
                   fontsize=10, weight='bold')
            
            # Draw arrow to next step
            if i < len(steps) - 1:
                ax.arrow(3, y_pos - 0.4, 0, -0.3, head_width=0.1, 
                        head_length=0.05, fc='black', ec='black')
        
        plt.title("Code Flow", fontsize=14, weight='bold')
        
        # Save to temporary file
        temp_fd, temp_path = tempfile.mkstemp(suffix=f'.{format_type}')
        os.close(temp_fd)
        
        if format_type.lower() in ['jpg', 'jpeg']:
            plt.savefig(temp_path, format='jpeg', dpi=300, bbox_inches='tight')
        else:
            plt.savefig(temp_path, format='png', dpi=300, bbox_inches='tight')
        
        plt.close(fig)
        return temp_path
        
    except Exception as e:
        app.logger.error(f"Error creating simple flowchart: {e}")
        return None
