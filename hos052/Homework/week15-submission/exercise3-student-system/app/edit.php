<?php
// Load the database connection
require 'db.php';

$error = '';

// Get the student id from the URL (GET) or from the form (POST)
$id = (int)($_GET['id'] ?? $_POST['id'] ?? 0);

// Load the current student data
$stmt = $conn->prepare("SELECT name, email, course FROM students WHERE id = ?");
$stmt->bind_param("i", $id);
$stmt->execute();
$stmt->bind_result($name, $email, $course);

// If the student does not exist, go back to the list
if (!$stmt->fetch()) {
    $stmt->close();
    header("Location: index.php");
    exit;
}
$stmt->close();

// Handle the form when it is submitted
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $name = trim($_POST['name'] ?? '');
    $email = trim($_POST['email'] ?? '');
    $course = trim($_POST['course'] ?? '');

    if ($name === '' || $email === '' || $course === '') {
        $error = 'All fields are required.';
    } elseif (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
        $error = 'Please enter a valid email address.';
    } else {
        // Update the student using a prepared statement
        $stmt = $conn->prepare("UPDATE students SET name = ?, email = ?, course = ? WHERE id = ?");
        $stmt->bind_param("sssi", $name, $email, $course, $id);
        $stmt->execute();
        $stmt->close();

        // Go back to the student list
        header("Location: index.php");
        exit;
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Edit Student</title>
  <style>
    body { font-family: Arial, sans-serif; background: #f4f6f8; margin: 0; padding: 30px; color: #333; }
    .container { max-width: 500px; margin: 0 auto; background: white; padding: 25px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.15); }
    h1 { margin-top: 0; }
    label { display: block; margin-top: 15px; font-weight: bold; }
    input { width: 100%; padding: 10px; margin-top: 5px; border: 1px solid #ccc; border-radius: 5px; box-sizing: border-box; }
    .btn { display: inline-block; padding: 10px 16px; border: none; border-radius: 5px; color: white; text-decoration: none; cursor: pointer; font-size: 14px; margin-top: 20px; }
    .btn-save { background: #16a34a; }
    .btn-cancel { background: #6b7280; }
    .error { background: #fee2e2; color: #991b1b; padding: 10px; border-radius: 5px; margin-bottom: 10px; }
  </style>
</head>
<body>
  <div class="container">
    <h1>Edit Student</h1>

    <?php if ($error !== ''): ?>
      <div class="error"><?= h($error) ?></div>
    <?php endif; ?>

    <form method="post" action="edit.php">
      <input type="hidden" name="id" value="<?= (int)$id ?>">

      <label for="name">Name</label>
      <input type="text" id="name" name="name" value="<?= h($name) ?>" required>

      <label for="email">Email</label>
      <input type="email" id="email" name="email" value="<?= h($email) ?>" required>

      <label for="course">Course</label>
      <input type="text" id="course" name="course" value="<?= h($course) ?>" required>

      <button class="btn btn-save" type="submit">Update</button>
      <a class="btn btn-cancel" href="index.php">Cancel</a>
    </form>
  </div>
</body>
</html>