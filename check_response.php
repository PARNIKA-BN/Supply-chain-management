<?php
session_start();


$conn = new mysqli("localhost", "root", "", "user_management");

if ($conn->connect_error) {
  die(json_encode(array("hasSubmitted" => false)));
}

$vendor_id = $_SESSION['user_id'];
$productId = $_GET['productId'];

$sql = "SELECT * FROM vendor_attribute_responses WHERE vendor_id = ? AND product_id = ?";
$stmt = $conn->prepare($sql);
$stmt->bind_param("ss", $vendor_id, $productId);
$stmt->execute();
$result = $stmt->get_result();

$hasSubmitted = ($result->num_rows > 0) ? true : false;

echo json_encode(array("hasSubmitted" => $hasSubmitted));

$stmt->close();
$conn->close();
?>