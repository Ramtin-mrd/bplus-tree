import math

# =========================
# Node & B+ Tree Implementation
# =========================

class Node:
    def __init__(self, order):
        self.order = order
        self.values = []
        self.keys = []
        self.next_key = None
        self.parent = None
        self.is_leaf = False

class BplusTree:
    def __init__(self, order):
        self.root = Node(order)
        self.root.is_leaf = True

    def insert(self, value, data_pointer):
        value = int(value)
        leaf = self._find_leaf(value)
        self._insert_in_leaf(leaf, value, data_pointer)
        if len(leaf.values) == leaf.order:
            self._split_node(leaf)

    def _find_leaf(self, value):
        current_node = self.root
        while not current_node.is_leaf:
            for i, key in enumerate(current_node.values):
                if value < key:
                    current_node = current_node.keys[i]
                    break
                elif i + 1 == len(current_node.values):
                    current_node = current_node.keys[i + 1]
                    break
        return current_node

    def _insert_in_leaf(self, leaf, value, data_pointer):
        if value in leaf.values:
            index = leaf.values.index(value)
            leaf.keys[index].append(data_pointer)
        else:
            for i, key in enumerate(leaf.values):
                if value < key:
                    leaf.values.insert(i, value)
                    leaf.keys.insert(i, [data_pointer])
                    return
            leaf.values.append(value)
            leaf.keys.append([data_pointer])

    def _split_node(self, node):
        mid_index = len(node.values) // 2
        split_value = node.values[mid_index]
        new_node = Node(node.order)
        new_node.is_leaf = node.is_leaf
        new_node.parent = node.parent

        if node.is_leaf:
            new_node.values = node.values[mid_index:]
            new_node.keys = node.keys[mid_index:]
            node.values = node.values[:mid_index]
            node.keys = node.keys[:mid_index]
            new_node.next_key = node.next_key
            node.next_key = new_node
        else:
            new_node.values = node.values[mid_index + 1:]
            new_node.keys = node.keys[mid_index + 1:]
            node.values = node.values[:mid_index]
            node.keys = node.keys[:mid_index + 1]

            for child in new_node.keys:
                child.parent = new_node

        if node == self.root:
            new_root = Node(node.order)
            new_root.values = [split_value]
            new_root.keys = [node, new_node]
            node.parent = new_root
            new_node.parent = new_root
            self.root = new_root
        else:
            parent = node.parent
            self._insert_in_parent(parent, split_value, new_node)

    def _insert_in_parent(self, parent, value, new_child):
        for i, key in enumerate(parent.values):
            if value < key:
                parent.values.insert(i, value)
                parent.keys.insert(i + 1, new_child)
                break
        else:
            parent.values.append(value)
            parent.keys.append(new_child)

        if len(parent.values) == parent.order:
            self._split_node(parent)

    def delete(self, value):
        value = int(value)
        leaf = self._find_leaf(value)

        if value not in leaf.values:
            return False
        index = leaf.values.index(value)
        deleting_first = (index == 0)
        old_first = leaf.values[0]

        leaf.values.pop(index)
        leaf.keys.pop(index)

        min_keys = math.ceil((leaf.order - 1) / 2)

        if deleting_first and leaf.values and leaf is not self.root and len(leaf.values) >= min_keys:
            self._fix_parent_keys_after_delete(leaf, old_first, leaf.values[0])

        if len(leaf.values) < min_keys:
            self._rebalance(leaf)

        if len(self.root.values) == 0:
            if len(self.root.keys) == 1 and not self.root.is_leaf:
                self.root = self.root.keys[0]
                self.root.parent = None

        if not self.root.is_leaf:
            self._rebuild_internal_keys()

        return True

    def _fix_parent_keys_after_delete(self, node, old_key, new_key):
        child = node
        parent = node.parent
        while parent is not None:
            idx = parent.keys.index(child)
            if idx > 0:
                if parent.values[idx - 1] == old_key:
                    parent.values[idx - 1] = new_key
                break
            child = parent
            parent = parent.parent

    def _rebuild_internal_keys(self):
        def dfs(node):
            if node.is_leaf:
                return node.values[0] if node.values else None
            mins = []
            for child in node.keys:
                m = dfs(child)
                mins.append(m)
            node.values = [mins[i] for i in range(1, len(mins))]
            return mins[0] if mins else None
        if self.root:
            dfs(self.root)

    def _rebalance(self, node):
        if node == self.root:
            if len(node.values) == 0 and not node.is_leaf:
                self.root = node.keys[0]
                self.root.parent = None
            return

        parent = node.parent
        index = parent.keys.index(node)
        left_sibling = parent.keys[index - 1] if index > 0 else None
        right_sibling = parent.keys[index + 1] if index < len(parent.keys) - 1 else None
        min_keys = math.ceil((node.order - 1) / 2)

        if left_sibling and len(left_sibling.values) > min_keys:
            borrowed_value = left_sibling.values.pop(-1)
            borrowed_key = left_sibling.keys.pop(-1)
            if node.is_leaf:
                node.values.insert(0, borrowed_value)
                node.keys.insert(0, borrowed_key)
                parent.values[index - 1] = borrowed_value
            else:
                node.values.insert(0, parent.values[index - 1])
                node.keys.insert(0, borrowed_key)
                borrowed_key.parent = node
                parent.values[index - 1] = borrowed_value
        elif right_sibling and len(right_sibling.values) > min_keys:
            borrowed_value = right_sibling.values.pop(0)
            borrowed_key = right_sibling.keys.pop(0)
            if node.is_leaf:
                node.values.append(borrowed_value)
                node.keys.append(borrowed_key)
                parent.values[index] = right_sibling.values[0]
            else:
                node.values.append(parent.values[index])
                node.keys.append(borrowed_key)
                borrowed_key.parent = node
                parent.values[index] = borrowed_value
        else:
            if left_sibling:
                if node.is_leaf:
                    left_sibling.values.extend(node.values)
                    left_sibling.keys.extend(node.keys)
                    left_sibling.next_key = node.next_key
                else:
                    left_sibling.values.append(parent.values[index - 1])
                    left_sibling.values.extend(node.values)
                    left_sibling.keys.extend(node.keys)
                    for child in node.keys:
                        child.parent = left_sibling
                parent.values.pop(index - 1)
                parent.keys.pop(index)
            elif right_sibling:
                if node.is_leaf:
                    node.values.extend(right_sibling.values)
                    node.keys.extend(right_sibling.keys)
                    node.next_key = right_sibling.next_key
                else:
                    node.values.append(parent.values[index])
                    node.values.extend(right_sibling.values)
                    node.keys.extend(right_sibling.keys)
                    for child in right_sibling.keys:
                        child.parent = node
                parent.values.pop(index)
                parent.keys.pop(index + 1)

            if len(parent.values) < min_keys:
                self._rebalance(parent)

    def search(self, value):
        value = int(value)
        leaf = self._find_leaf(value)
        for i, key in enumerate(leaf.values):
            if key == value:
                return leaf.keys[i]
        return None

