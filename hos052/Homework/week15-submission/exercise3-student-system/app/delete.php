<?php
// Load the database connection
require 'db.php';

// Only delete when the request comes from the Delete button (POST)
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $id = (int)($_POST['id'] ?? 0);

    // Delete the student using a prepared statement
    $stmt = $conn->prepare("DELETE FROM students WHERE id = ?");
    $stmt->bind_param("i", $id);
    $stmt->execute();
    $stmt->close();
}

// Go back to the student list
header("Location: index.php");
exit;