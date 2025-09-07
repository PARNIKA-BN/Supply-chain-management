<?php
ini_set('display_errors', 1);
ini_set('display_startup_errors', 1);
error_reporting(E_ALL);

include 'config.php';

$sql = "SELECT buyer_id, product_id FROM buyers WHERE some_condition";
$result = $conn->query($sql);

$response = array();

if ($result->num_rows > 0) {
  while ($row = $result->fetch_assoc()) {
    $response[] = $row;
  }
} else {
  $response = array("status" => "error", "message" => "No IDs found");
}

$conn->close();

echo json_encode($response);
?>
