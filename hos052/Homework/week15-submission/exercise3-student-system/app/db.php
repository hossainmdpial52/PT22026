<?php
// Read database settings from environment variables set in docker-compose.yml
$host = getenv('DB_HOST');
$dbname = getenv('DB_NAME');
$user = getenv('DB_USER');
$password = getenv('DB_PASSWORD');

// Try to connect to MySQL, retry a few times in case the database is still starting
$conn = null;
for ($i = 0; $i < 10; $i++) {
    mysqli_report(MYSQLI_REPORT_OFF);
    $conn = @new mysqli($host, $user, $password, $dbname);
    if (!$conn->connect_error) {
        break;
    }
    sleep(2);
}

// Stop the page if the connection still failed
if ($conn->connect_error) {
    die("Database connection failed: " . $conn->connect_error);
}

// Create the students table if it does not exist yet
$conn->query("
    CREATE TABLE IF NOT EXISTS students (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(100) NOT NULL,
        course VARCHAR(100) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
");

// Helper function to safely print text inside HTML
function h($text) {
    return htmlspecialchars($text, ENT_QUOTES, 'UTF-8');
}
?>