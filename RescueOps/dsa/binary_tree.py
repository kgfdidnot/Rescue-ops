"""
Custom Binary Tree and Binary Search Tree (BST) implementations for RescueOps.
Includes insert, search, delete, and Inorder, Preorder, Postorder, and Level-order traversals.
"""

from __future__ import annotations

from typing import Any


class TreeNode:
    """A node in a binary tree."""

    def __init__(self, value: Any) -> None:
        self.value = value
        self.left: TreeNode | None = None
        self.right: TreeNode | None = None


class BinaryTree:
    """General Binary Tree with level-order insertion and standard traversals."""

    def __init__(self) -> None:
        self.root: TreeNode | None = None

    def insert_level_order(self, value: Any) -> None:
        """Insert a value in the first available level-order slot."""
        new_node = TreeNode(value)
        if self.root is None:
            self.root = new_node
            return

        queue: list[TreeNode] = [self.root]
        while queue:
            current = queue.pop(0)
            if current.left is None:
                current.left = new_node
                return
            queue.append(current.left)

            if current.right is None:
                current.right = new_node
                return
            queue.append(current.right)

    def inorder(self) -> list[Any]:
        """Left -> Root -> Right traversal."""
        result: list[Any] = []
        self._inorder_rec(self.root, result)
        return result

    def _inorder_rec(self, node: TreeNode | None, result: list[Any]) -> None:
        if node is not None:
            self._inorder_rec(node.left, result)
            result.append(node.value)
            self._inorder_rec(node.right, result)

    def preorder(self) -> list[Any]:
        """Root -> Left -> Right traversal."""
        result: list[Any] = []
        self._preorder_rec(self.root, result)
        return result

    def _preorder_rec(self, node: TreeNode | None, result: list[Any]) -> None:
        if node is not None:
            result.append(node.value)
            self._preorder_rec(node.left, result)
            self._preorder_rec(node.right, result)

    def postorder(self) -> list[Any]:
        """Left -> Right -> Root traversal."""
        result: list[Any] = []
        self._postorder_rec(self.root, result)
        return result

    def _postorder_rec(self, node: TreeNode | None, result: list[Any]) -> None:
        if node is not None:
            self._postorder_rec(node.left, result)
            self._postorder_rec(node.right, result)
            result.append(node.value)

    def level_order(self) -> list[Any]:
        """Breadth-first level-order traversal."""
        if self.root is None:
            return []
        result: list[Any] = []
        queue: list[TreeNode] = [self.root]
        while queue:
            node = queue.pop(0)
            result.append(node.value)
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)
        return result


class BinarySearchTree(BinaryTree):
    """Binary Search Tree (BST) where left < root < right."""

    def insert(self, value: Any) -> None:
        """Insert a value into the BST while preserving the BST property."""
        self.root = self._insert_rec(self.root, value)

    def _insert_rec(self, node: TreeNode | None, value: Any) -> TreeNode:
        if node is None:
            return TreeNode(value)
        if value < node.value:
            node.left = self._insert_rec(node.left, value)
        elif value > node.value:
            node.right = self._insert_rec(node.right, value)
        return node

    def search(self, value: Any) -> bool:
        """Return True if value exists in the BST. Average Time: O(log n)."""
        current = self.root
        while current is not None:
            if value == current.value:
                return True
            if value < current.value:
                current = current.left
            else:
                current = current.right
        return False

    def delete(self, value: Any) -> bool:
        """Delete a value from the BST. Returns True if found and deleted."""
        if not self.search(value):
            return False
        self.root = self._delete_rec(self.root, value)
        return True

    def _delete_rec(self, node: TreeNode | None, value: Any) -> TreeNode | None:
        if node is None:
            return None
        if value < node.value:
            node.left = self._delete_rec(node.left, value)
        elif value > node.value:
            node.right = self._delete_rec(node.right, value)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            successor = self._min_node(node.right)
            node.value = successor.value
            node.right = self._delete_rec(node.right, successor.value)
        return node

    @staticmethod
    def _min_node(node: TreeNode) -> TreeNode:
        current = node
        while current.left is not None:
            current = current.left
        return current
