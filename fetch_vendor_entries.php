<?php
header('Content-Type: application/json');
session_start();

if (!isset($_SESSION['user_id'])) {
    echo json_encode(array("status" => "error", "message" => "User not logged in"));
    exit();
}

$conn = new mysqli("localhost", "root", "", "user_management");

if ($conn->connect_error) {
    error_log("Connection failed: " . $conn->connect_error);
    die(json_encode(array("status" => "error", "message" => "Database connection failed")));
}

$data = json_decode(file_get_contents("php://input"), true);

$productId = $data['productId'] ?? null;
$vendorId = $_SESSION['user_id']; 

if ($productId === null) {
    echo json_encode(array("status" => "error", "message" => "Product ID is required"));
    exit();
}

$query = "SELECT * FROM vendor_responses WHERE vendor_id = ? AND product_id = ?";
$stmt = $conn->prepare($query);
$stmt->bind_param("ii", $vendorId, $productId);

if ($stmt->execute()) {
    $result = $stmt->get_result();
    $entries = $result->fetch_all(MYSQLI_ASSOC);
    echo json_encode(array("status" => "success", "data" => $entries));
} else {
    error_log("Error fetching entries: " . $stmt->error);
    echo json_encode(array("status" => "error", "message" => "Error fetching entries"));
}

$stmt->close();
$conn->close();
?>
