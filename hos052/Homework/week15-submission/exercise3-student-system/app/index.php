<?php
// Load the database connection
require 'db.php';

// Get all students from the database
$result = $conn->query("SELECT id, name, email, course FROM students ORDER BY id ASC");
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Student Management System</title>
  <style>
    body { font-family: Arial, sans-serif; background: #f4f6f8; margin: 0; padding: 30px; color: #333; }
    .container { max-width: 900px; margin: 0 auto; background: white; padding: 25px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.15); }
    h1 { margin-top: 0; }
    table { width: 100%; border-collapse: collapse; margin-top: 15px; }
    th, td { padding: 10px; border-bottom: 1px solid #ddd; text-align: left; }
    th { background: #1f2937; color: white; }
    .btn { display: inline-block; padding: 8px 14px; border: none; border-radius: 5px; color: white; text-decoration: none; cursor: pointer; font-size: 14px; }
    .btn-add { background: #2563eb; }
    .btn-edit { background: #16a34a; }
    .btn-delete { background: #dc2626; }
    form.inline { display: inline; }
    .empty { margin-top: 20px; color: #666; }
  </style>
</head>
<body>
  <div class="container">
    <h1>Student Management System</h1>
    <a class="btn btn-add" href="add.php">+ Add Student</a>

    <?php if ($result && $result->num_rows > 0): ?>
      <table>
        <tr>
          <th>ID</th>
          <th>Name</th>
          <th>Email</th>
          <th>Course</th>
          <th>Actions</th>
        </tr>
        <?php while ($row = $result->fetch_assoc()): ?>
          <tr>
            <td><?= h($row['id']) ?></td>
            <td><?= h($row['name']) ?></td>
            <td><?= h($row['email']) ?></td>
            <td><?= h($row['course']) ?></td>
            <td>
              <a class="btn btn-edit" href="edit.php?id=<?= (int)$row['id'] ?>">Edit</a>
              <form class="inline" method="post" action="delete.php"
                    onsubmit="return confirm('Delete this student?');">
                <input type="hidden" name="id" value="<?= (int)$row['id'] ?>">
                <button class="btn btn-delete" type="submit">Delete</button>
              </form>
            </td>
          </tr>
        <?php endwhile; ?>
      </table>
    <?php else: ?>
      <p class="empty">No students registered yet. Click "Add Student" to create the first one.</p>
    <?php endif; ?>
  </div>
</body>
</html>