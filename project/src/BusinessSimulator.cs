using System;
using System.Collections.Generic;
using System.Threading;
using PizzaSystem.Data;
using PizzaSystem.Realtime;

namespace PizzaSystem.Server
{
    /// <summary>
    /// Автономная симуляция живой работы пиццерии (ускоренный бизнес-конвейер).
    /// Создаёт реалистичные заказы и двигает их по этапам Кухня -> Печь -> Выдача -> Курьер -> Доставлен.
    /// </summary>
    public static class BusinessSimulator
    {
        private static IDatabase _db;
        private static Thread _thread;
        private static volatile bool _running;
        private static volatile bool _enabled = true;
        private static readonly Random _rng = new Random();
        private static int _tickCount = 0;

        public static bool Enabled
        {
            get { return _enabled; }
            set { _enabled = value; }
        }

        public static int TickCount { get { return _tickCount; } }

        private static readonly string[] CustomerNames = {
            "Алексей Морозов", "Мария Соколова", "Дмитрий Волков", "Екатерина Новикова",
            "Иван Петров", "Анна Кузнецова", "Сергей Смирнов", "Ольга Лебедева",
            "Никита Фёдоров", "Полина Егорова", "Гость зала", "Гость киоска"
        };

        private static readonly string[] Addresses = {
            "ул. Тверская, 14, кв. 42", "пр. Ленина, 88, кв. 15", "ул. Гагарина, 23, под. 2",
            "ул. Пушкина, 7, оф. 304", "ул. Мира, 51, кв. 19", "ул. Советская, 102, кв. 64",
            "наб. Космонавтов, 5, кв. 8", "ул. Горького, 31, кв. 11"
        };

        private static readonly string[] Sizes = { "25 см", "30 см", "35 см" };
        private static readonly string[] Doughs = { "Традиционное", "Тонкое" };
        private static readonly string[] PayMethods = { "Card", "SBP", "Cash" };

        public static void Start(IDatabase db)
        {
            if (_running) return;
            _db = db;
            _running = true;
            _thread = new Thread(Loop) { IsBackground = true, Name = "ElchosBusinessSimulator" };
            _thread.Start();
            Console.WriteLine("[Автопилот] Живая симуляция бизнеса пиццерии запущена (интервал 10 сек).");
        }

        public static void Stop()
        {
            _running = false;
        }

        private static void Loop()
        {
            // Даём серверу 2 секунды на полный прогрев
            Thread.Sleep(2000);
            try
            {
                if (_db != null)
                {
                    // Закрываем старые зависшие заказы с прошлых запусков, чтобы на KDS не было больших таймеров
                    string cutoff = DateTime.UtcNow.AddMinutes(-15).ToString("yyyy-MM-ddTHH:mm:ssZ");
                    string now = DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ");
                    _db.ExecuteNonQuery(
                        "UPDATE Orders SET Status = 'Delivered', DeliveredAt = ? " +
                        "WHERE Status IN ('Created', 'Cooking', 'Oven', 'Ready', 'OnTheWay') AND CreatedAt < ?;",
                        now, cutoff);

                    // Стартовая волна: сразу создаём 4 живых заказа, чтобы бизнес кипел с первой секунды
                    for (int s = 0; s < 4; s++)
                    {
                        MaybeCreateOrder(true);
                        if (s > 0) StepActiveOrder();
                    }
                }
            }
            catch { }

            while (_running)
            {
                try
                {
                    if (_enabled && _db != null)
                    {
                        _tickCount++;
                        StepActiveOrder();
                        if (_tickCount % 2 == 0) StepActiveOrder();
                        MaybeCreateOrder(false);
                    }
                }
                catch (Exception ex)
                {
                    Console.WriteLine("[Автопилот] Пропуск тика: " + ex.Message);
                }

                // Высокая проходимость: тик каждые 4 секунды
                for (int i = 0; i < 8 && _running; i++)
                    Thread.Sleep(500);
            }
        }

        private static void StepActiveOrder()
        {
            var active = _db.Query(
                "SELECT Id, OrderNumber, OrderType, Status FROM Orders " +
                "WHERE Status IN ('Created', 'Cooking', 'Oven', 'Ready', 'OnTheWay') " +
                "ORDER BY Id ASC LIMIT 8;");

            if (active.Count == 0) return;

            // Двигаем один случайный активный заказ (чаще самый старый)
            var ord = active[_rng.Next(Math.Min(active.Count, 3))];
            long id = Convert.ToInt64(ord["Id"]);
            string orderNum = Convert.ToString(ord["OrderNumber"]);
            string orderType = Convert.ToString(ord["OrderType"]);
            string cur = Convert.ToString(ord["Status"]);

            string next = null;
            string timeCol = null;
            string actor = "Повар (Автопилот)";

            if (cur == "Created") { next = "Cooking"; timeCol = "CookingStartedAt"; }
            else if (cur == "Cooking") { next = "Oven"; timeCol = null; }
            else if (cur == "Oven") { next = "Ready"; timeCol = "ReadyAt"; }
            else if (cur == "Ready")
            {
                if (orderType == "Delivery") { next = "OnTheWay"; timeCol = null; actor = "Курьер (Автопилот)"; }
                else { next = "Delivered"; timeCol = "DeliveredAt"; actor = "Выдача (Автопилот)"; }
            }
            else if (cur == "OnTheWay")
            {
                next = "Delivered";
                timeCol = "DeliveredAt";
                actor = "Курьер (Автопилот)";
            }

            if (next == null) return;

            string now = DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ");
            if (timeCol != null)
                _db.ExecuteNonQuery("UPDATE Orders SET Status = ?, " + timeCol + " = ? WHERE Id = ?;", next, now, id);
            else
                _db.ExecuteNonQuery("UPDATE Orders SET Status = ? WHERE Id = ?;", next, id);

            EventBus.Publish("order_status_updated", new
            {
                id = id,
                orderNumber = orderNum,
                status = next,
                actor = actor,
                updatedAt = now
            });
        }

        private static void MaybeCreateOrder(bool force)
        {
            var cntObj = _db.ExecuteScalar(
                "SELECT COUNT(*) FROM Orders WHERE Status IN ('Created', 'Cooking', 'Oven', 'Ready', 'OnTheWay');");
            int activeCount = cntObj != null ? Convert.ToInt32(cntObj) : 0;

            // Хорошая проходимость: держим 5..8 живых заказов одновременно
            if (activeCount >= 8) return;
            if (!force && activeCount >= 5 && _rng.Next(100) > 65) return;

            var products = _db.Query("SELECT Id, Name, BasePrice FROM Products WHERE IsAvailable = 1 LIMIT 30;");
            if (products.Count == 0) return;

            int itemsCount = _rng.Next(1, 4);
            double total = 0;
            var chosen = new List<Dictionary<string, object>>();
            for (int i = 0; i < itemsCount; i++)
            {
                var p = products[_rng.Next(products.Count)];
                chosen.Add(p);
                total += Convert.ToDouble(p["BasePrice"]);
            }

            string[] types = { "Delivery", "Delivery", "DineIn", "Pickup" };
            string oType = types[_rng.Next(types.Length)];
            string name = oType == "DineIn" ? "Гость киоска" : CustomerNames[_rng.Next(CustomerNames.Length - 2)];
            string phone = "+7 (9" + _rng.Next(10, 99) + ") " + _rng.Next(100, 999) + "-" + _rng.Next(10, 99) + "-" + _rng.Next(10, 99);
            string addr = oType == "Delivery" ? Addresses[_rng.Next(Addresses.Length)] : (oType == "Pickup" ? "Самовывоз (ул. Тверская, 10)" : "В зале");
            string pay = PayMethods[_rng.Next(PayMethods.Length)];
            string tableNum = oType == "DineIn" ? ("Столик " + _rng.Next(1, 12)) : "";
            string now = DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ");

            var maxIdObj = _db.ExecuteScalar("SELECT COALESCE(MAX(Id), 100) FROM Orders;");
            long nextNum = (maxIdObj != null ? Convert.ToInt64(maxIdObj) : 100) + 1;
            string orderNumber = "#" + nextNum;

            long orderId = _db.InsertAndGetId(
                "INSERT INTO Orders (OrderNumber, OrderType, UserId, CustomerName, CustomerPhone, DeliveryAddress, Comment, PaymentMethod, PaymentStatus, TotalAmount, DiscountAmount, PromoCode, Status, CreatedAt, TableNumber) " +
                "VALUES (?, ?, NULL, ?, ?, ?, ?, ?, 'Paid', ?, 0, NULL, 'Created', ?, ?);",
                orderNumber, oType, name, phone, addr, "[Автопилот]", pay, Math.Round(total, 2), now, tableNum);

            foreach (var p in chosen)
            {
                long pid = Convert.ToInt64(p["Id"]);
                string pname = Convert.ToString(p["Name"]);
                double price = Convert.ToDouble(p["BasePrice"]);
                string sz = Sizes[_rng.Next(Sizes.Length)];
                string dg = Doughs[_rng.Next(Doughs.Length)];
                _db.ExecuteNonQuery(
                    "INSERT INTO OrderItems (OrderId, ProductId, ProductName, SizeName, DoughName, SelectedToppings, Quantity, UnitPrice, TotalPrice) " +
                    "VALUES (?, ?, ?, ?, ?, '[]', 1, ?, ?);",
                    orderId, pid, pname, sz, dg, price, price);
            }

            EventBus.Publish("order_created", new
            {
                id = orderId,
                orderNumber = orderNumber,
                orderType = oType,
                customerName = name,
                totalAmount = Math.Round(total, 2),
                status = "Created",
                createdAt = now
            });
        }
    }
}
