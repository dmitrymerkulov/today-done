<?php
session_start();

// Load environment variables
$env = parse_ini_file('../.env');
define('DB_HOST', $env['DB_HOST']);
define('DB_PORT', $env['DB_PORT']);
define('DB_USER', $env['DB_USER']);
define('DB_PASSWORD', $env['DB_PASSWORD']);
define('DB_NAME', $env['DB_NAME']);
define('ADMIN_USER', $env['ADMIN_USER'] ?? 'admin');
define('ADMIN_PASSWORD', $env['ADMIN_PASSWORD'] ?? 'admin');

// Database connection
try {
    $pdo = new PDO("mysql:host=" . DB_HOST . ";port=" . DB_PORT . ";dbname=" . DB_NAME . ";charset=utf8", DB_USER, DB_PASSWORD);
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
} catch (PDOException $e) {
    die("Ошибка подключения: " . $e->getMessage());
}

// Check if user is logged in
if (!isset($_SESSION['loggedin']) && !in_array(basename($_SERVER['PHP_SELF']), ['login.php', 'logout.php'])) {
    header('Location: login.php');
    exit;
}

// Get current page
$page = $_GET['page'] ?? 'dashboard';
?>

<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Админ-панель SWBot</title>
    <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700&family=Roboto:wght@400;500&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="css/admin.css">
</head>
<body>
    <!-- Sidebar -->
    <aside>
        <div>
            <h1>SNAKE-WOOD BOT TG ADMIN</h1>
        </div>
        <nav>
            <a href="index.php?page=dashboard" class="<?php echo $page == 'dashboard' ? 'active' : ''; ?>">Главная</a>
            <a href="index.php?page=users" class="<?php echo $page == 'users' ? 'active' : ''; ?>">Пользователи</a>
            <a href="index.php?page=products" class="<?php echo $page == 'products' ? 'active' : ''; ?>">Товары</a>
            <a href="index.php?page=categories" class="<?php echo $page == 'categories' ? 'active' : ''; ?>">Категории</a>
            <a href="index.php?page=orders" class="<?php echo $page == 'orders' ? 'active' : ''; ?>">Заказы</a>
            <a href="index.php?page=order_items" class="<?php echo $page == 'order_items' ? 'active' : ''; ?>">Элементы заказа</a>
            <a href="index.php?page=cart_items" class="<?php echo $page == 'cart_items' ? 'active' : ''; ?>">Корзина</a>
            <a href="logout.php">Выход</a>
        </nav>
    </aside>

    <!-- Main Content -->
    <main>
        <?php
        switch ($page) {
            case 'dashboard':
                include 'dashboard.php';
                break;
            case 'users':
                include 'users.php';
                break;
            case 'products':
                include 'products.php';
                break;
            case 'categories':
                include 'categories.php';
                break;
            case 'orders':
                include 'orders.php';
                break;
            case 'order_items':
                include 'order_items.php';
                break;
            case 'cart_items':
                include 'cart_items.php';
                break;
            default:
                echo '<h2>Добро пожаловать в админ-панель SWBot</h2>';
                echo '<p>Выберите раздел в боковом меню для управления базой данных.</p>';
        }
        ?>
    </main>
</body>
</html>