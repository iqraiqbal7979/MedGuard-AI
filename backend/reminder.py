import schedule
import time
from datetime import datetime

# ─────────────────────────────────────────
# In-memory list to store all active reminders
# Each entry is a dict with 'medicine', 'time', and 'dosage' keys
# ─────────────────────────────────────────
reminders = []


# ─────────────────────────────────────────
# Step 1: Add a New Reminder
# ─────────────────────────────────────────
def add_reminder(medicine_name: str, reminder_time: str, dosage: str = "") -> None:
    """
    Adds a new medicine reminder to the reminders list.

    Args:
        medicine_name : Name of the medicine (e.g. "Aspirin")
        reminder_time : Time in 24-hour format (e.g. "08:00")
        dosage        : Optional dosage amount (e.g. "81mg")
    """
    reminder = {
        "medicine": medicine_name,
        "time":     reminder_time,
        "dosage":   dosage
    }
    reminders.append(reminder)

    print(f"✅ Reminder added successfully!")
    print(f"   💊 Medicine : {medicine_name}")
    print(f"   ⏰ Time     : {reminder_time}")
    if dosage:
        print(f"   📏 Dosage   : {dosage}")


# ─────────────────────────────────────────
# Step 2: Trigger a Reminder Notification
# ─────────────────────────────────────────
def trigger_reminder(medicine_name: str, dosage: str = "") -> None:
    """
    Called automatically by the scheduler at the specified time.
    Prints a prominent reminder notification to the console.
    """
    # Get the current time in 12-hour format for display
    now = datetime.now().strftime("%I:%M %p")

    print("\n" + "🔔" * 20)
    print(f"⏰ MEDICINE REMINDER!")
    print(f"💊 Medicine : {medicine_name}")
    if dosage:
        print(f"📏 Dosage   : {dosage}")
    print(f"🕐 Time     : {now}")
    print(f"💡 Please take your medicine now!")
    print("🔔" * 20 + "\n")


# ─────────────────────────────────────────
# Step 3: Schedule All Reminders
# ─────────────────────────────────────────
def schedule_reminders() -> None:
    """
    Iterates through all stored reminders and registers each one
    with the scheduler to fire daily at the specified time.
    """
    print("\n⏰ Scheduling reminders...")

    for reminder in reminders:
        medicine = reminder['medicine']
        time_str = reminder['time']
        dosage   = reminder['dosage']

        # Register a daily job that calls trigger_reminder at the given time
        schedule.every().day.at(time_str).do(
            trigger_reminder,
            medicine_name=medicine,
            dosage=dosage
        )
        print(f"✅ {medicine} — reminder set for {time_str}")


# ─────────────────────────────────────────
# Step 4: Display All Active Reminders
# ─────────────────────────────────────────
def show_reminders() -> None:
    """
    Prints a formatted list of all currently stored reminders.
    Shows a message if no reminders have been added yet.
    """
    if not reminders:
        print("\n❌ No reminders found!")
        return

    print("\n" + "═" * 40)
    print("📋 YOUR REMINDERS:")
    print("═" * 40)

    for i, r in enumerate(reminders, 1):
        print(f"{i}. 💊 {r['medicine']}")
        print(f"   ⏰ Time  : {r['time']}")
        if r['dosage']:
            print(f"   📏 Dosage: {r['dosage']}")
        print("─" * 40)


# ─────────────────────────────────────────
# Step 5: Delete a Reminder by Medicine Name
# ─────────────────────────────────────────
def delete_reminder(medicine_name: str) -> None:
    """
    Removes all reminders matching the given medicine name (case-insensitive).
    Also clears any scheduled jobs associated with that medicine.
    """
    global reminders
    before = len(reminders)

    # Filter out reminders that match the given medicine name
    reminders = [r for r in reminders if r['medicine'].lower() != medicine_name.lower()]

    if len(reminders) < before:
        print(f"✅ Reminder for '{medicine_name}' deleted successfully!")
        schedule.clear(medicine_name)  # Remove associated scheduled job
    else:
        print(f"❌ No reminder found for '{medicine_name}'!")


# ─────────────────────────────────────────
# Entry Point — Demo / Test Run
# ─────────────────────────────────────────
if __name__ == "__main__":
    print("⏰ MedGuard — Medicine Reminder System")
    print("─" * 40)

    # Add sample reminders for testing
    add_reminder("Aspirin",   "08:00", "81mg")
    add_reminder("Warfarin",  "09:00", "5mg")
    add_reminder("Metformin", "13:00", "500mg")

    # Display all added reminders
    show_reminders()

    # Register all reminders with the scheduler
    schedule_reminders()

    # Start the scheduling loop — checks and fires due jobs every 30 seconds
    print("\n✅ Reminder system is running!")
    print("⏳ Waiting for reminders... (Ctrl+C to stop)\n")

    while True:
        schedule.run_pending()
        time.sleep(30)  # Poll every 30 seconds to check for due reminders