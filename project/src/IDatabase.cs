// IDatabase.cs - Универсальный интерфейс слоя данных (PostgreSQL / SQLite)
using System;
using System.Collections.Generic;

namespace PizzaSystem.Data
{
    public interface IDatabase : IDisposable
    {
        string ProviderName { get; }
        string ServerVersion { get; }
        void ExecuteScript(string sqlScript);
        int ExecuteNonQuery(string sql, params object[] parameters);
        long InsertAndGetId(string sql, params object[] parameters);
        object ExecuteScalar(string sql, params object[] parameters);
        List<Dictionary<string, object>> Query(string sql, params object[] parameters);
    }
}
