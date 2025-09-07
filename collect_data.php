<?php
$servername = "localhost";
$username = "root";
$password = "";
$dbname = "user_management";

$conn = new mysqli($servername, $username, $password, $dbname);

if ($conn->connect_error) {
    die("Connection failed: " . $conn->connect_error);
}

$sql = "
    SELECT r.response_id, r.product_id, p.productName, r.status, rr.requirement_name, rr.requirement_value, u.name as vendor_name, u.user_type 
    FROM responses r
    JOIN products p ON r.product_id = p.product_id
    LEFT JOIN response_requirements rr ON r.response_id = rr.response_id
    LEFT JOIN users u ON r.vendor_id = u.id
    WHERE u.user_type = 'vendor'";

$result = $conn->query($sql);
$data = [];
while ($row = $result->fetch_assoc()) {
    $data[] = $row;
}
$conn->close();

$file = fopen('vendor_data.csv', 'w');
fputcsv($file, array_keys($data[0]));
foreach ($data as $row) {
    fputcsv($file, $row);
}
fclose($file);

echo "Data collected and saved to vendor_data.csv";
?>
