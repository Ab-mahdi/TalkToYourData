using Microsoft.EntityFrameworkCore;
using System.Transactions;
using Expense_Tracker.Models; // Namespace der Transaction-Klasse


namespace expences_Traker.Models
{
    public class ApplicationDbcontext:DbContext
    {
        public ApplicationDbcontext(DbContextOptions options) : base(options)
        {}

        public DbSet<Expense_Tracker.Models.Transaction> Transactions { get; set; }
        public DbSet<Category> Categories { get; set; }

    }
}
