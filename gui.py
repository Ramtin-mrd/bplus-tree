import tkinter as tk
from tkinter import ttk, messagebox
from bplustree import BplusTree
import random
import datetime

class BPlusTreeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("B+ Tree Visualizer")
        self.root.geometry("900x650")
        self.root.configure(bg="#f5f5f5")
        
        self.tree = BplusTree(3)
        self.node_positions = {}
        self.highlight_value = None
        
        self.setup_ui()
        self.draw_tree()
    
    # ---------------------
    # UI setup
    # ---------------------
    def setup_ui(self):
        control_frame = tk.Frame(self.root, bg="white", bd=1, relief="solid")
        control_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(control_frame, text="Order:", bg="white").grid(row=0, column=0, padx=(10,5), pady=10)
        self.order_var = tk.StringVar(value="3")
        order_combo = ttk.Combobox(control_frame, textvariable=self.order_var, values=["3", "4", "5"], width=5, state="readonly")
        order_combo.grid(row=0, column=1, padx=5, pady=10)
        order_combo.bind("<<ComboboxSelected>>", self.change_order)
        
        tk.Label(control_frame, text="Insert:", bg="white").grid(row=0, column=2, padx=(20,5), pady=10)
        self.insert_entry = tk.Entry(control_frame, width=10)
        self.insert_entry.grid(row=0, column=3, padx=5, pady=10)
        self.insert_entry.bind("<Return>", lambda e: self.insert_value())
        tk.Button(control_frame, text="Insert", command=self.insert_value).grid(row=0, column=4, padx=5, pady=10)
        
        tk.Label(control_frame, text="Delete:", bg="white").grid(row=0, column=5, padx=(20,5), pady=10)
        self.delete_entry = tk.Entry(control_frame, width=10)
        self.delete_entry.grid(row=0, column=6, padx=5, pady=10)
        self.delete_entry.bind("<Return>", lambda e: self.delete_value())
        tk.Button(control_frame, text="Delete", command=self.delete_value).grid(row=0, column=7, padx=5, pady=10)
        
        tk.Label(control_frame, text="Search:", bg="white").grid(row=0, column=8, padx=(20,5), pady=10)
        self.search_entry = tk.Entry(control_frame, width=10)
        self.search_entry.grid(row=0, column=9, padx=5, pady=10)
        self.search_entry.bind("<Return>", lambda e: self.search_value())
        tk.Button(control_frame, text="Search", command=self.search_value).grid(row=0, column=10, padx=(5,10), pady=10)
        
        btn_frame = tk.Frame(self.root, bg="#f5f5f5")
        btn_frame.pack(fill="x", padx=10)
        
        tk.Button(btn_frame, text="Random Insert", command=self.random_insert).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Sample Data", command=self.sample_data).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Clear", command=self.clear_tree).pack(side="left", padx=5)
        
        canvas_frame = tk.Frame(self.root, bg="white", bd=1, relief="solid")
        canvas_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.canvas = tk.Canvas(canvas_frame, bg="white", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        
        log_frame = tk.Frame(self.root, bg="white", bd=1, relief="solid")
        log_frame.pack(fill="x", padx=10, pady=(0,10))
        
        tk.Label(log_frame, text="Log:", bg="white", anchor="w").pack(fill="x", padx=10, pady=(5,0))
        self.log_text = tk.Text(log_frame, height=4, font=("Courier", 10), bd=0)
        self.log_text.pack(fill="x", padx=10, pady=5)
        self.log("Ready.")
    
    # ---------------------
    # Logger
    # ---------------------
    def log(self, message):
        time_str = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_text.insert("end", f"[{time_str}] {message}\n")
        self.log_text.see("end")
    
    # ---------------------
    # Tree operations
    # ---------------------
    def change_order(self, event=None):
        order = int(self.order_var.get())
        self.tree = BplusTree(order)
        self.log(f"Order changed to {order}. Tree cleared.")
        self.draw_tree()
    
    def insert_value(self):
        try:
            value = int(self.insert_entry.get())
            self.tree.insert(value, f"Data for {value}")
            self.log(f"Inserted: {value}")
            self.highlight_value = value
            self.draw_tree()
            self.insert_entry.delete(0, "end")
            self.root.after(1000, self.clear_highlight)
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number")
    
    def delete_value(self):
        try:
            value = int(self.delete_entry.get())
            if self.tree.delete(value):
                self.log(f"Deleted: {value}")
            else:
                self.log(f"Value {value} not found")
            self.draw_tree()
            self.delete_entry.delete(0, "end")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number")
    
    def search_value(self):
        try:
            value = int(self.search_entry.get())
            result = self.tree.search(value)
            if result:
                self.log(f"Found: {value}")
                self.highlight_value = value
                self.draw_tree()
                self.root.after(1500, self.clear_highlight)
            else:
                self.log(f"Value {value} not found")
            self.search_entry.delete(0, "end")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number")
    
    def random_insert(self):
        value = random.randint(0, 999)
        self.tree.insert(value, f"Data for {value}")
        self.log(f"Inserted: {value}")
        self.highlight_value = value
        self.draw_tree()
        self.root.after(1000, self.clear_highlight)
    
    def sample_data(self):
        values = [458, 589, 635, 128, 264]
        for v in values:
            self.tree.insert(v, f"Data for {v}")
        self.log(f"Inserted: {', '.join(map(str, values))}")
        self.draw_tree()
    
    def clear_tree(self):
        order = int(self.order_var.get())
        self.tree = BplusTree(order)
        self.log("Tree cleared")
        self.draw_tree()
    
    def clear_highlight(self):
        self.highlight_value = None
        self.draw_tree()
    
    # ---------------------
    # Drawing the tree
    # ---------------------
    def get_tree_levels(self):
        levels = []
        current_level = [self.tree.root]
        while current_level:
            levels.append(current_level)
            next_level = []
            for node in current_level:
                if not node.is_leaf:
                    next_level.extend(node.keys)
            current_level = next_level
        return levels
    
    def draw_tree(self):
        self.canvas.delete("all")
        self.node_positions = {}
        
        if not self.tree.root.values:
            self.canvas.create_text(
                self.canvas.winfo_width() // 2 or 400,
                150,
                text="Tree is empty. Insert values to begin.",
                fill="#999",
                font=("Arial", 12, "italic")
            )
            return
        
        levels = self.get_tree_levels()
        self.canvas.update()
        canvas_width = self.canvas.winfo_width() or 800
        
        level_height = 70
        start_y = 40
        
        for level_idx, level in enumerate(levels):
            y = start_y + level_idx * level_height
            total_width = sum(len(node.values) * 35 + 10 for node in level) + (len(level) - 1) * 30
            start_x = (canvas_width - total_width) // 2
            
            x = start_x
            for node in level:
                node_width = len(node.values) * 35 + 10
                center_x = x + node_width // 2
                self.node_positions[id(node)] = (center_x, y, node_width)
                x += node_width + 30
        
        for level_idx, level in enumerate(levels[:-1]):
            for node in level:
                parent_pos = self.node_positions.get(id(node))
                if parent_pos and not node.is_leaf:
                    px, py, pw = parent_pos
                    for child in node.keys:
                        child_pos = self.node_positions.get(id(child))
                        if child_pos:
                            cx, cy, cw = child_pos
                            self.canvas.create_line(px, py + 15, cx, cy - 15, fill="#333", width=1)
        
        if levels:
            leaf_level = levels[-1]
            for i, node in enumerate(leaf_level[:-1]):
                if node.next_key:
                    pos1 = self.node_positions.get(id(node))
                    pos2 = self.node_positions.get(id(node.next_key))
                    if pos1 and pos2:
                        x1, y1, w1 = pos1
                        x2, y2, w2 = pos2
                        self.canvas.create_line(
                            x1 + w1 // 2, y1,
                            x2 - w2 // 2, y2,
                            fill="#666", width=1, dash=(4, 4)
                        )
        
        for level_idx, level in enumerate(levels):
            for node in level:
                pos = self.node_positions.get(id(node))
                if pos:
                    x, y, width = pos
                    self.draw_node(node, x, y, width)
    
    def draw_node(self, node, x, y, width):
        height = 30
        left = x - width // 2
        top = y - height // 2
        
        border_color = "#666" if node.is_leaf else "#333"
        border_width = 1 if node.is_leaf else 2
        
        self.canvas.create_rectangle(left, top, left + width, top + height, outline=border_color, width=border_width, fill="white")
        
        cell_width = 35
        for i, value in enumerate(node.values):
            cell_x = left + 5 + i * cell_width
            
            if value == self.highlight_value:
                self.canvas.create_rectangle(cell_x, top + 2, cell_x + cell_width - 5, top + height - 2, fill="#ffeb3b", outline="")
            
            self.canvas.create_text(cell_x + (cell_width - 5) // 2, y, text=str(value), font=("Courier", 11, "bold"))
            
            if i < len(node.values) - 1:
                sep_x = cell_x + cell_width - 2
                self.canvas.create_line(sep_x, top + 3, sep_x, top + height - 3, fill="#ddd")


if __name__ == "__main__":
    root = tk.Tk()
    app = BPlusTreeGUI(root)
    root.mainloop()

