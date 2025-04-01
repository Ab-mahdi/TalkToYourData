import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as patches

class CNCProcessVisualizer:
    def __init__(self):
        self.G = nx.DiGraph()
        self.pos = None
        self.colors = {
            'start_end': '#4CAF50',
            'cnc': '#FFE4B5',
            'robot': '#98FB98',
            'transport': '#E6E6FA',
            'time': '#FFB6C1'
        }
        
    def create_nodes(self):
        """Create all process nodes"""
        # Add nodes with their properties
        nodes = [
            ('start', {'type': 'start_end', 'label': 'Start'}),
            ('r1_prep', {'type': 'robot', 'label': 'R1: Vorbereitung'}),
            ('cnc1_load', {'type': 'cnc', 'label': 'CNC1 Einlegen\n(3s)'}),
            ('cnc1_process', {'type': 'cnc', 'label': 'CNC1 Bearbeitung\n(50s)'}),
            ('cnc1_unload', {'type': 'robot', 'label': 'R1: Entnahme\n(3s)'}),
            ('transfer', {'type': 'transport', 'label': 'Förderband'}),
            ('r2_pickup', {'type': 'robot', 'label': 'R2: Aufnahme\n(3s)'}),
            ('cnc2_load', {'type': 'cnc', 'label': 'CNC2 Einlegen\n(3s)'}),
            ('cnc2_process', {'type': 'cnc', 'label': 'CNC2 Bearbeitung\n(37s)'}),
            ('cnc2_unload', {'type': 'robot', 'label': 'R2: Entnahme\n(3s)'}),
            ('klt_sort', {'type': 'robot', 'label': 'KLT Sortierung\n(3s)'}),
            ('end', {'type': 'start_end', 'label': 'Ende'})
        ]
        
        self.G.add_nodes_from(nodes)
        
    def create_edges(self):
        """Create process flow edges"""
        edges = [
            ('start', 'r1_prep'),
            ('r1_prep', 'cnc1_load'),
            ('cnc1_load', 'cnc1_process'),
            ('cnc1_process', 'cnc1_unload'),
            ('cnc1_unload', 'transfer'),
            ('transfer', 'r2_pickup'),
            ('r2_pickup', 'cnc2_load'),
            ('cnc2_load', 'cnc2_process'),
            ('cnc2_process', 'cnc2_unload'),
            ('cnc2_unload', 'klt_sort'),
            ('klt_sort', 'end')
        ]
        
        self.G.add_edges_from(edges)
        
    def create_layout(self):
        """Create custom layout for better visualization"""
        # Create positions manually for better control
        self.pos = {
            'start': (0, 0),
            'r1_prep': (1, 0),
            'cnc1_load': (2, 0),
            'cnc1_process': (3, 0),
            'cnc1_unload': (4, 0),
            'transfer': (5, 0),
            'r2_pickup': (6, 0),
            'cnc2_load': (7, 0),
            'cnc2_process': (8, 0),
            'cnc2_unload': (9, 0),
            'klt_sort': (10, 0),
            'end': (11, 0)
        }
        
    def draw_process(self):
        """Draw the complete process visualization"""
        plt.figure(figsize=(20, 10))
        
        # Draw nodes
        for node, attr in self.G.nodes(data=True):
            node_color = self.colors[attr['type']]
            nx.draw_networkx_nodes(self.G, self.pos, 
                                 nodelist=[node],
                                 node_color=node_color,
                                 node_size=3000)
        
        # Draw edges
        nx.draw_networkx_edges(self.G, self.pos, 
                             edge_color='gray',
                             arrows=True,
                             arrowsize=20)
        
        # Add parallel process indicator
        plt.plot([3, 8], [0.3, 0.3], 'r--', label='Parallel Processing')
        
        # Add labels
        labels = nx.get_node_attributes(self.G, 'label')
        nx.draw_networkx_labels(self.G, self.pos, labels, font_size=8)
        
        # Add title and legend
        plt.title('CNC Fertigungsprozess\nGesamttaktzeit: 56 Sekunden', 
                 pad=20, fontsize=14)
        
        # Add legend
        legend_elements = [
            patches.Patch(facecolor=self.colors['cnc'], label='CNC Prozesse'),
            patches.Patch(facecolor=self.colors['robot'], label='Roboter'),
            patches.Patch(facecolor=self.colors['transport'], label='Transport'),
            patches.Patch(facecolor=self.colors['start_end'], label='Start/Ende')
        ]
        plt.legend(handles=legend_elements, loc='upper center', 
                  bbox_to_anchor=(0.5, -0.1), ncol=4)
        
        plt.axis('off')
        plt.tight_layout()
        
    def visualize(self, filename='cnc_process.png'):
        """Create and save the complete visualization"""
        self.create_nodes()
        self.create_edges()
        self.create_layout()
        self.draw_process()
        plt.savefig(filename, bbox_inches='tight', dpi=300)
        plt.close()
        
        # Print process statistics
        self.print_statistics()
        
    def print_statistics(self):
        """Print process timing statistics"""
        print("""
        Prozess Statistiken:
        -------------------
        CNC 1 Bearbeitungszeit: 50 Sekunden
        CNC 2 Bearbeitungszeit: 37 Sekunden
        Roboter Handling Zeit: 6 Sekunden
        Gesamttaktzeit: 56 Sekunden
        """)

def main():
    visualizer = CNCProcessVisualizer()
    visualizer.visualize()
    print("Visualisierung wurde als 'cnc_process.png' gespeichert.")

if __name__ == '__main__':
    main()

    "http://root:Mahdi123@169.254.225.89/mjpg/video.mjpg"