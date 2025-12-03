class BTreeNode:
    def __init__(self, t, leaf=False):
        self.t = t  # Minimum degree
        self.leaf = leaf
        self.keys = []
        self.values = []
        self.children = []

    def search(self, key):
        i = 0
        while i < len(self.keys) and key > self.keys[i]:
            i += 1
        if i < len(self.keys) and self.keys[i] == key:
            return self.values[i]
        if self.leaf:
            return None
        return self.children[i].search(key)

    def insert_non_full(self, key, value):
        i = len(self.keys) - 1
        if self.leaf:
            while i >= 0 and key < self.keys[i]:
                i -= 1
            self.keys.insert(i + 1, key)
            self.values.insert(i + 1, value)
        else:
            while i >= 0 and key < self.keys[i]:
                i -= 1
            i += 1
            if len(self.children[i].keys) == 2 * self.t - 1:
                self.split_child(i)
                if key > self.keys[i]:
                    i += 1
            self.children[i].insert_non_full(key, value)

    def split_child(self, i):
        t = self.t
        y = self.children[i]
        z = BTreeNode(t, y.leaf)
        z.keys = y.keys[t:]
        z.values = y.values[t:]
        if not y.leaf:
            z.children = y.children[t:]
            
        median_key = y.keys[t-1]
        median_val = y.values[t-1]
        
        y.keys = y.keys[:t - 1]
        y.values = y.values[:t - 1]
        if not y.leaf:
            y.children = y.children[:t]
        self.children.insert(i + 1, z)
        self.keys.insert(i, median_key)
        self.values.insert(i, median_val)

class BTree:
    def __init__(self, t=2):
        self.t = t
        self.root = BTreeNode(t, True)

    def search(self, key):
        return self.root.search(key)

    def insert(self, key, value):
        r = self.root
        if len(r.keys) == 2 * self.t - 1:
            s = BTreeNode(self.t, False)
            s.children.append(r)
            s.split_child(0)
            self.root = s
            self._insert_non_full(s, key, value)
        else:
            self._insert_non_full(r, key, value)

    def _insert_non_full(self, node, key, value):
        node.insert_non_full(key, value)

    def traverse(self):
        result = []
        self._traverse(self.root, result)
        return result

    def _traverse(self, node, result):
        for i in range(len(node.keys)):
            if not node.leaf:
                self._traverse(node.children[i], result)
            result.append((node.keys[i], node.values[i]))
        if not node.leaf:
            self._traverse(node.children[-1], result)

