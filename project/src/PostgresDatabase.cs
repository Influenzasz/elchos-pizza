// PostgresDatabase.cs - Промышленный драйвер PostgreSQL на базе Npgsql (с пулом соединений и защитой от SQLi)
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Net.Sockets;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using Npgsql;

namespace PizzaSystem.Data
{
    public class PostgresDatabase : IDatabase
    {
        private readonly string _connStr;
        private readonly string _serverVersion;

        public string ProviderName { get { return "PostgreSQL"; } }
        public string ServerVersion { get { return _serverVersion; } }

        // Маппинг lowercase имен колонок PostgreSQL обратно в каноничный PascalCase API/Фронтенда
        private static readonly Dictionary<string, string> ColumnCaseMap = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
        {
            { "id", "Id" },
            { "email", "Email" },
            { "phone", "Phone" },
            { "password", "Password" },
            { "fullname", "FullName" },
            { "address", "Address" },
            { "role", "Role" },
            { "createdat", "CreatedAt" },
            { "lastlogin", "LastLogin" },
            { "isactive", "IsActive" },
            { "bonusbalance", "BonusBalance" },
            { "name", "Name" },
            { "icon", "Icon" },
            { "slug", "Slug" },
            { "displayorder", "DisplayOrder" },
            { "diameter", "Diameter" },
            { "multiplier", "Multiplier" },
            { "weightgrams", "WeightGrams" },
            { "priceadd", "PriceAdd" },
            { "price", "Price" },
            { "category", "Category" },
            { "imageurl", "ImageUrl" },
            { "isavailable", "IsAvailable" },
            { "categoryid", "CategoryId" },
            { "categoryname", "CategoryName" },
            { "description", "Description" },
            { "baseprice", "BasePrice" },
            { "badge", "Badge" },
            { "ispizza", "IsPizza" },
            { "calories", "Calories" },
            { "ingredientname", "IngredientName" },
            { "unit", "Unit" },
            { "currentstock", "CurrentStock" },
            { "minstock", "MinStock" },
            { "costperunit", "CostPerUnit" },
            { "lastrestocked", "LastRestocked" },
            { "islowstock", "IsLowStock" },
            { "ordernumber", "OrderNumber" },
            { "ordertype", "OrderType" },
            { "userid", "UserId" },
            { "customername", "CustomerName" },
            { "customerphone", "CustomerPhone" },
            { "deliveryaddress", "DeliveryAddress" },
            { "comment", "Comment" },
            { "paymentmethod", "PaymentMethod" },
            { "paymentstatus", "PaymentStatus" },
            { "totalamount", "TotalAmount" },
            { "discountamount", "DiscountAmount" },
            { "promocode", "PromoCode" },
            { "status", "Status" },
            { "cookingstartedat", "CookingStartedAt" },
            { "readyat", "ReadyAt" },
            { "deliveredat", "DeliveredAt" },
            { "courierid", "CourierId" },
            { "tablenumber", "TableNumber" },
            { "orderid", "OrderId" },
            { "productid", "ProductId" },
            { "productname", "ProductName" },
            { "sizename", "SizeName" },
            { "doughname", "DoughName" },
            { "selectedtoppings", "SelectedToppings" },
            { "quantity", "Quantity" },
            { "unitprice", "UnitPrice" },
            { "totalprice", "TotalPrice" },
            { "code", "Code" },
            { "discountpercent", "DiscountPercent" },
            { "minorderamount", "MinOrderAmount" },
            { "username", "UserName" },
            { "action", "Action" },
            { "details", "Details" },
            { "ipaddress", "IpAddress" },
            { "timestamp", "Timestamp" },
            { "cashierid", "CashierId" },
            { "cashiername", "CashierName" },
            { "openedat", "OpenedAt" },
            { "closedat", "ClosedAt" },
            { "initialcash", "InitialCash" },
            { "cashsales", "CashSales" },
            { "cardsales", "CardSales" },
            { "sbpsales", "SBPSales" },
            { "totalorders", "TotalOrders" },
            { "totalrevenue", "TotalRevenue" },
            { "cashtotal", "CashTotal" },
            { "cardtotal", "CardTotal" },
            { "sbptotal", "SBPTotal" },
            { "totalsold", "TotalSold" },
            { "revenue", "Revenue" },
            { "cnt", "Cnt" },
            { "rating", "Rating" },
            { "isapproved", "IsApproved" },
            { "label", "Label" },
            { "entrance", "Entrance" },
            { "floor", "Floor" },
            { "apartment", "Apartment" },
            { "intercom", "Intercom" },
            { "isdefault", "IsDefault" },
            { "delta", "Delta" },
            { "reason", "Reason" }
        };

        public PostgresDatabase(string connectionString, string pgBinPath = null, string pgDataPath = null)
        {
            _connStr = connectionString;

            // Автоподъем локального портативного PostgreSQL, если порт 5432 еще спит
            if (_connStr.IndexOf("127.0.0.1", StringComparison.OrdinalIgnoreCase) >= 0 ||
                _connStr.IndexOf("localhost", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                EnsureLocalPostgresRunning(pgBinPath, pgDataPath);
            }

            Exception lastEx = null;
            for (int attempt = 0; attempt < 25; attempt++)
            {
                try
                {
                    using (var conn = new NpgsqlConnection(_connStr))
                    {
                        conn.Open();
                        _serverVersion = "PostgreSQL " + conn.PostgreSqlVersion.ToString();
                        lastEx = null;
                        break;
                    }
                }
                catch (Exception ex)
                {
                    lastEx = ex;
                    if (ex.Message.IndexOf("57P03", StringComparison.OrdinalIgnoreCase) >= 0 ||
                        ex.Message.IndexOf("starting up", StringComparison.OrdinalIgnoreCase) >= 0 ||
                        ex.Message.IndexOf("refused", StringComparison.OrdinalIgnoreCase) >= 0)
                    {
                        Thread.Sleep(400);
                        continue;
                    }
                    throw;
                }
            }
            if (lastEx != null) throw lastEx;
        }

        private static bool IsPortOpen(string host, int port)
        {
            try
            {
                using (var client = new TcpClient())
                {
                    var res = client.BeginConnect(host, port, null, null);
                    bool ok = res.AsyncWaitHandle.WaitOne(TimeSpan.FromMilliseconds(350));
                    if (ok && client.Connected)
                    {
                        client.EndConnect(res);
                        return true;
                    }
                }
            }
            catch { }
            return false;
        }

        public static void EnsureLocalPostgresRunning(string pgBinPath, string pgDataPath)
        {
            if (IsPortOpen("127.0.0.1", 5432)) return;

            string bin = !string.IsNullOrEmpty(pgBinPath) ? pgBinPath : @"D:\projects\_deps\pgsql\bin";
            string data = !string.IsNullOrEmpty(pgDataPath) ? pgDataPath : @"D:\projects\_deps\pgdata";
            string pgCtl = Path.Combine(bin, "pg_ctl.exe");
            if (!File.Exists(pgCtl) || !Directory.Exists(data)) return;

            try
            {
                Console.WriteLine("[PostgreSQL] Запуск локального кластера PostgreSQL 16...");
                string logFile = Path.Combine(Path.GetDirectoryName(data) ?? data, "pg.log");
                var psi = new ProcessStartInfo
                {
                    FileName = pgCtl,
                    Arguments = string.Format("-D \"{0}\" -l \"{1}\" -o \"-p 5432 -h 127.0.0.1\" start", data, logFile),
                    UseShellExecute = false,
                    CreateNoWindow = true,
                    WindowStyle = ProcessWindowStyle.Hidden
                };
                Process.Start(psi);

                for (int i = 0; i < 20; i++)
                {
                    Thread.Sleep(250);
                    if (IsPortOpen("127.0.0.1", 5432)) break;
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine("[PostgreSQL] Не удалось автозапустить pg_ctl: " + ex.Message);
            }
        }

        private static string NormalizeColName(string raw)
        {
            string mapped;
            if (ColumnCaseMap.TryGetValue(raw, out mapped)) return mapped;
            return raw;
        }

        // Перевод позиционных ? в именованные @p0, @p1 + адаптация мелких функций SQLite -> PostgreSQL
        private static string TranslateSql(string sql)
        {
            if (string.IsNullOrEmpty(sql)) return sql;

            // 1. Адаптация синтаксиса схемы и скалярного MAX(0, ...)
            string s = Regex.Replace(sql, @"INTEGER\s+PRIMARY\s+KEY\s+AUTOINCREMENT", "SERIAL PRIMARY KEY", RegexOptions.IgnoreCase);
            s = Regex.Replace(s, @"\bMAX\s*\(\s*0\s*,", "GREATEST(0,", RegexOptions.IgnoreCase);
            s = Regex.Replace(s, @"\bIFNULL\s*\(", "COALESCE(", RegexOptions.IgnoreCase);

            // 2. Замена ? -> @p0, @p1 вне строковых литералов
            var sb = new StringBuilder(s.Length + 16);
            bool inSingle = false;
            int pIdx = 0;
            for (int i = 0; i < s.Length; i++)
            {
                char ch = s[i];
                if (ch == '\'')
                {
                    sb.Append(ch);
                    if (inSingle && i + 1 < s.Length && s[i + 1] == '\'')
                    {
                        sb.Append(s[++i]);
                    }
                    else
                    {
                        inSingle = !inSingle;
                    }
                }
                else if (ch == '?' && !inSingle)
                {
                    sb.Append("@p");
                    sb.Append(pIdx++);
                }
                else
                {
                    sb.Append(ch);
                }
            }
            return sb.ToString();
        }

        private static void BindParams(NpgsqlCommand cmd, object[] parameters)
        {
            if (parameters == null) return;
            for (int i = 0; i < parameters.Length; i++)
            {
                object val = parameters[i];
                cmd.Parameters.AddWithValue("@p" + i, val == null ? (object)DBNull.Value : val);
            }
        }

        private static object ConvertDbValue(object val)
        {
            if (val == null || val == DBNull.Value) return null;
            if (val is int) return Convert.ToInt64(val);
            if (val is short) return Convert.ToInt64(val);
            if (val is decimal) return Convert.ToDouble(val);
            if (val is float) return Convert.ToDouble(val);
            if (val is bool) return ((bool)val) ? 1L : 0L;
            return val;
        }

        public void ExecuteScript(string sqlScript)
        {
            string translated = TranslateSql(sqlScript);
            using (var conn = new NpgsqlConnection(_connStr))
            {
                conn.Open();
                using (var cmd = new NpgsqlCommand(translated, conn))
                {
                    cmd.CommandTimeout = 60;
                    cmd.ExecuteNonQuery();
                }
            }
        }

        public int ExecuteNonQuery(string sql, params object[] parameters)
        {
            string translated = TranslateSql(sql);
            using (var conn = new NpgsqlConnection(_connStr))
            {
                conn.Open();
                using (var cmd = new NpgsqlCommand(translated, conn))
                {
                    BindParams(cmd, parameters);
                    return cmd.ExecuteNonQuery();
                }
            }
        }

        public long InsertAndGetId(string sql, params object[] parameters)
        {
            string translated = TranslateSql(sql).Trim();
            if (translated.EndsWith(";")) translated = translated.Substring(0, translated.Length - 1).TrimEnd();
            if (translated.IndexOf("RETURNING", StringComparison.OrdinalIgnoreCase) < 0)
            {
                translated += " RETURNING id;";
            }
            using (var conn = new NpgsqlConnection(_connStr))
            {
                conn.Open();
                using (var cmd = new NpgsqlCommand(translated, conn))
                {
                    BindParams(cmd, parameters);
                    object res = cmd.ExecuteScalar();
                    return res != null && res != DBNull.Value ? Convert.ToInt64(res) : 0L;
                }
            }
        }

        public object ExecuteScalar(string sql, params object[] parameters)
        {
            string translated = TranslateSql(sql);
            using (var conn = new NpgsqlConnection(_connStr))
            {
                conn.Open();
                using (var cmd = new NpgsqlCommand(translated, conn))
                {
                    BindParams(cmd, parameters);
                    object res = cmd.ExecuteScalar();
                    return ConvertDbValue(res);
                }
            }
        }

        public List<Dictionary<string, object>> Query(string sql, params object[] parameters)
        {
            string translated = TranslateSql(sql);
            var results = new List<Dictionary<string, object>>();
            using (var conn = new NpgsqlConnection(_connStr))
            {
                conn.Open();
                using (var cmd = new NpgsqlCommand(translated, conn))
                {
                    BindParams(cmd, parameters);
                    using (var reader = cmd.ExecuteReader())
                    {
                        int colCount = reader.FieldCount;
                        string[] colNames = new string[colCount];
                        for (int i = 0; i < colCount; i++)
                        {
                            colNames[i] = NormalizeColName(reader.GetName(i));
                        }

                        while (reader.Read())
                        {
                            var row = new Dictionary<string, object>(StringComparer.OrdinalIgnoreCase);
                            for (int i = 0; i < colCount; i++)
                            {
                                row[colNames[i]] = reader.IsDBNull(i) ? null : ConvertDbValue(reader.GetValue(i));
                            }
                            results.Add(row);
                        }
                    }
                }
            }
            return results;
        }

        public void Dispose()
        {
            NpgsqlConnection.ClearAllPools();
        }
    }
}
