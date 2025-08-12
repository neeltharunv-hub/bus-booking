#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
College Bus Seat Booking System - Streamlit Application
========================================================

Features:
- Student Management (Add, View, Search)
- Bus Management (Add, View, Seat Maps)
- Booking System (Book, Cancel, Reschedule)
- Double-booking Prevention
- Real-time Seat Visualization
- Data Persistence (JSON Files)

Syllabus Mappin
- Unit III: Control Flow (if/else, loops, menu navigation)
- Unit IV: Lists, Tuples (seat arrays, data structures)
- Unit V: OOP (Student, Bus, Booking classes), File I/O (JSON persistence)

Author: College Programming Department
Date: August 2025
"""

import streamlit as st
import json
import os
from datetime import datetime
from typing import Dict, List, Tuple, Optional

# Configuration
DATA_DIR = "data"
FILES = {
    "students": os.path.join(DATA_DIR, "students.json"),
    "buses": os.path.join(DATA_DIR, "buses.json"),
    "bookings": os.path.join(DATA_DIR, "bookings.json")
}

# ════════════════════════════════════════════════════════════════════════════════
# DOMAIN CLASSES (Object-Oriented Programming)
# ════════════════════════════════════════════════════════════════════════════════

class Student:
    """Student class to manage student information and operations"""

    def __init__(self, sid: str, name: str, email: str, phone: str):
        self.sid = sid
        self.name = name
        self.email = email
        self.phone = phone

    def to_dict(self) -> Dict:
        """Convert student object to dictionary for JSON serialization"""
        return self.__dict__

    @classmethod
    def from_dict(cls, data: Dict):
        """Create student object from dictionary"""
        return cls(**data)

    def __str__(self):
        return f"{self.sid} | {self.name} | {self.email}"

    def get_display_info(self) -> str:
        """Get formatted display information"""
        return f"ID: {self.sid} | Name: {self.name} | Email: {self.email} | Phone: {self.phone}"


class Bus:
    """Bus class to manage bus information and seat operations"""

    def __init__(self, bid: str, route: str, departure: str, 
                 total_seats: int, fare: float, seat_avail: List[bool] = None):
        self.bid = bid
        self.route = route
        self.departure = departure
        self.total_seats = total_seats
        self.fare = fare
        # Initialize seat availability (Lists concept)
        self.seat_avail = seat_avail if seat_avail is not None else [True] * total_seats

    def available_seats(self) -> List[int]:
        """Get list of available seat numbers (Lists and List Comprehensions)"""
        return [i + 1 for i, available in enumerate(self.seat_avail) if available]

    def booked_seats(self) -> List[int]:
        """Get list of booked seat numbers"""
        return [i + 1 for i, available in enumerate(self.seat_avail) if not available]

    def is_seat_available(self, seat_no: int) -> bool:
        """Check if specific seat is available (Control Flow)"""
        if 1 <= seat_no <= self.total_seats:
            return self.seat_avail[seat_no - 1]
        return False

    def book_seat(self, seat_no: int) -> bool:
        """
        Book a specific seat with double-booking prevention
        Returns True if successful, False if seat unavailable
        """
        # Control Flow: Input validation and availability check
        if self.is_seat_available(seat_no):
            self.seat_avail[seat_no - 1] = False
            return True
        return False

    def cancel_seat(self, seat_no: int) -> bool:
        """Cancel booking for a specific seat"""
        if 1 <= seat_no <= self.total_seats and not self.seat_avail[seat_no - 1]:
            self.seat_avail[seat_no - 1] = True
            return True
        return False

    def get_seat_map(self, seats_per_row: int = 4) -> str:
        """Generate visual seat map representation"""
        rows = []
        for i in range(0, self.total_seats, seats_per_row):
            row = []
            for j in range(seats_per_row):
                idx = i + j
                if idx < self.total_seats:
                    seat_num = idx + 1
                    # Visual indicators: Green for available, Red for booked
                    emoji = "🟩" if self.seat_avail[idx] else "🟥"
                    row.append(f"{emoji}{seat_num:02}")
            rows.append("  ".join(row))
        return "\n".join(rows)

    def get_occupancy_rate(self) -> float:
        """Calculate bus occupancy percentage"""
        booked_count = sum(1 for available in self.seat_avail if not available)
        return (booked_count / self.total_seats) * 100

    def to_dict(self) -> Dict:
        """Convert bus object to dictionary for JSON serialization"""
        return {
            "bid": self.bid,
            "route": self.route,
            "departure": self.departure,
            "total_seats": self.total_seats,
            "fare": self.fare,
            "seat_avail": self.seat_avail
        }

    @classmethod
    def from_dict(cls, data: Dict):
        """Create bus object from dictionary"""
        return cls(
            data["bid"], data["route"], data["departure"],
            data["total_seats"], data["fare"], data["seat_avail"]
        )

    def __str__(self):
        available_count = sum(self.seat_avail)
        return (f"{self.bid} | {self.route} | {self.departure} | "
                f"Available: {available_count}/{self.total_seats} | ₹{self.fare}")


class Booking:
    """Booking class to manage individual booking records"""

    def __init__(self, bkid: str, sid: str, bid: str, seat_no: int, 
                 status: str = "CONFIRMED", booked_on: str = None):
        self.bkid = bkid
        self.sid = sid
        self.bid = bid
        self.seat_no = seat_no
        self.status = status  # CONFIRMED, CANCELLED, RESCHEDULED
        self.booked_on = booked_on or datetime.now().strftime("%Y-%m-%d %H:%M")

    def to_dict(self) -> Dict:
        """Convert booking object to dictionary for JSON serialization"""
        return self.__dict__

    @classmethod
    def from_dict(cls, data: Dict):
        """Create booking object from dictionary"""
        return cls(**data)

    def __str__(self):
        return (f"{self.bkid} | Student: {self.sid} | Bus: {self.bid} | "
                f"Seat: {self.seat_no} | Status: {self.status}")

    def get_detailed_info(self, students: Dict, buses: Dict) -> str:
        """Get detailed booking information with student and bus details"""
        student_name = students.get(self.sid, Student("", "Unknown", "", "")).name
        bus_route = buses.get(self.bid, Bus("", "Unknown", "", 0, 0.0)).route
        fare = buses.get(self.bid, Bus("", "Unknown", "", 0, 0.0)).fare

        return (f"{self.bkid} | {student_name} | {bus_route} | "
                f"Seat {self.seat_no} | {self.status} | ₹{fare}")


# ════════════════════════════════════════════════════════════════════════════════
# FILE I/O OPERATIONS (Persistence Layer)
# ════════════════════════════════════════════════════════════════════════════════

def ensure_data_directory():
    """Create data directory and initialize JSON files if they don't exist"""
    os.makedirs(DATA_DIR, exist_ok=True)
    for file_path in FILES.values():
        if not os.path.exists(file_path):
            with open(file_path, "w") as f:
                json.dump({}, f, indent=2)

def load_data_from_json(file_path: str, class_type):
    """Load data from JSON file and convert to objects"""
    try:
        with open(file_path, "r") as f:
            raw_data = json.load(f)
        return {key: class_type.from_dict(value) for key, value in raw_data.items()}
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_data_to_json(file_path: str, data: Dict):
    """Save object data to JSON file"""
    try:
        with open(file_path, "w") as f:
            json.dump({key: obj.to_dict() for key, obj in data.items()}, 
                     f, indent=2, ensure_ascii=False)
    except Exception as e:
        st.error(f"Error saving data: {str(e)}")

def load_all_data() -> Tuple[Dict, Dict, Dict]:
    """Load all data from JSON files"""
    ensure_data_directory()
    students = load_data_from_json(FILES["students"], Student)
    buses = load_data_from_json(FILES["buses"], Bus)
    bookings = load_data_from_json(FILES["bookings"], Booking)
    return students, buses, bookings

def save_all_data(students: Dict, buses: Dict, bookings: Dict):
    """Save all data to JSON files"""
    save_data_to_json(FILES["students"], students)
    save_data_to_json(FILES["buses"], buses)
    save_data_to_json(FILES["bookings"], bookings)

# ════════════════════════════════════════════════════════════════════════════════
# BUSINESS LOGIC FUNCTIONS
# ════════════════════════════════════════════════════════════════════════════════

def generate_booking_id(existing_bookings: Dict) -> str:
    """Generate unique booking ID"""
    return f"BK{len(existing_bookings) + 1:04d}"

def make_booking(student_id: str, bus_id: str, seat_no: int, 
                students: Dict, buses: Dict, bookings: Dict) -> Tuple[bool, str]:
    """
    Make a new booking with comprehensive validation
    Returns: (success: bool, message: str)
    """
    # Control Flow: Input validation
    if student_id not in students:
        return False, "Student not found"

    if bus_id not in buses:
        return False, "Bus not found"

    bus = buses[bus_id]

    # Double-booking prevention
    if not bus.book_seat(seat_no):
        return False, "Seat not available or already booked"

    # Create booking
    booking_id = generate_booking_id(bookings)
    bookings[booking_id] = Booking(booking_id, student_id, bus_id, seat_no)

    return True, f"Booking successful! Booking ID: {booking_id}"

def cancel_booking(booking_id: str, buses: Dict, bookings: Dict) -> Tuple[bool, str]:
    """Cancel an existing booking"""
    if booking_id not in bookings:
        return False, "Booking not found"

    booking = bookings[booking_id]
    if booking.status != "CONFIRMED":
        return False, "Booking already cancelled or modified"

    # Free the seat
    bus = buses[booking.bid]
    bus.cancel_seat(booking.seat_no)
    booking.status = "CANCELLED"

    return True, "Booking cancelled successfully"

def reschedule_booking(booking_id: str, new_bus_id: str, new_seat_no: int,
                      buses: Dict, bookings: Dict) -> Tuple[bool, str]:
    """Reschedule an existing booking to a different bus/seat"""
    if booking_id not in bookings:
        return False, "Booking not found"

    booking = bookings[booking_id]
    if booking.status != "CONFIRMED":
        return False, "Can only reschedule confirmed bookings"

    if new_bus_id not in buses:
        return False, "New bus not found"

    new_bus = buses[new_bus_id]

    # Try to book new seat
    if not new_bus.book_seat(new_seat_no):
        return False, "New seat not available"

    # Free old seat
    old_bus = buses[booking.bid]
    old_bus.cancel_seat(booking.seat_no)

    # Update booking
    booking.bid = new_bus_id
    booking.seat_no = new_seat_no
    booking.status = "RESCHEDULED"

    return True, "Booking rescheduled successfully"

# ════════════════════════════════════════════════════════════════════════════════
# STREAMLIT APPLICATION UI
# ════════════════════════════════════════════════════════════════════════════════

def initialize_session_state():
    """Initialize Streamlit session state with data"""
    if "data_loaded" not in st.session_state:
        st.session_state.students, st.session_state.buses, st.session_state.bookings = load_all_data()
        st.session_state.data_loaded = True

def save_session_data():
    """Save current session data to files"""
    save_all_data(st.session_state.students, st.session_state.buses, st.session_state.bookings)

# ────────────────────────────────────────────────────────────────────────────────
# STREAMLIT PAGES
# ────────────────────────────────────────────────────────────────────────────────

def render_dashboard():
    """Render the dashboard page with system overview"""
    st.title("📊 System Dashboard")

    # Get current data
    students = st.session_state.students
    buses = st.session_state.buses
    bookings = st.session_state.bookings

    # Statistics Cards
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Students", len(students))

    with col2:
        st.metric("Total Buses", len(buses))

    with col3:
        active_bookings = len([b for b in bookings.values() 
                              if b.status in ["CONFIRMED", "RESCHEDULED"]])
        st.metric("Active Bookings", active_bookings)

    with col4:
        total_revenue = sum(buses[b.bid].fare for b in bookings.values()
                           if b.status in ["CONFIRMED", "RESCHEDULED"])
        st.metric("Total Revenue", f"₹{total_revenue:.2f}")

    # Recent Bookings
    st.subheader("📋 Recent Bookings")
    if bookings:
        recent_bookings = sorted(bookings.values(), 
                               key=lambda x: x.booked_on, reverse=True)[:5]
        for booking in recent_bookings:
            status_emoji = "✅" if booking.status == "CONFIRMED" else                           "🔄" if booking.status == "RESCHEDULED" else "❌"
            st.write(f"{status_emoji} {booking.get_detailed_info(students, buses)}")
    else:
        st.info("No bookings yet")

    # Bus Occupancy Overview
    st.subheader("🚌 Bus Occupancy Overview")
    if buses:
        for bus in buses.values():
            occupancy = bus.get_occupancy_rate()
            progress_color = "normal" if occupancy < 80 else "inverse"
            st.progress(occupancy / 100, text=f"{bus.bid} - {bus.route} ({occupancy:.1f}% full)")
    else:
        st.info("No buses available")

def render_students_page():
    """Render the students management page"""
    st.title("👩‍🎓 Student Management")

    # Add Student Form
    st.subheader("➕ Add New Student")
    with st.form("add_student_form"):
        col1, col2 = st.columns(2)

        with col1:
            student_id = st.text_input("Student ID", placeholder="e.g., S001")
            name = st.text_input("Full Name", placeholder="e.g., John Doe")

        with col2:
            email = st.text_input("Email", placeholder="e.g., john@college.edu")
            phone = st.text_input("Phone", placeholder="e.g., 9876543210")

        submitted = st.form_submit_button("Add Student", type="primary")

        if submitted:
            # Control Flow: Input validation
            if not all([student_id, name, email, phone]):
                st.error("All fields are required!")
            elif student_id in st.session_state.students:
                st.error("Student ID already exists!")
            elif not email.endswith(('@college.edu', '@student.edu','@woxsen.edu.in')):
                st.error("Please use college email address! ending with @woxsen.edu.in")
            else:
                # Add student
                st.session_state.students[student_id] = Student(student_id, name, email, phone)
                save_session_data()
                st.success(f"Student {name} added successfully!")
                st.rerun()

    # Display Students
    st.subheader("📚 Registered Students")
    if st.session_state.students:
        # Search functionality
        search_term = st.text_input("🔍 Search Students", placeholder="Search by name, ID, or email")

        filtered_students = st.session_state.students
        if search_term:
            filtered_students = {
                sid: student for sid, student in st.session_state.students.items()
                if search_term.lower() in student.name.lower() or 
                   search_term.lower() in student.sid.lower() or
                   search_term.lower() in student.email.lower()
            }

        if filtered_students:
            for student in filtered_students.values():
                with st.expander(f"{student.sid} - {student.name}"):
                    st.write(student.get_display_info())
        else:
            st.info("No students found matching search criteria")
    else:
        st.info("No students registered yet")

def render_buses_page():
    """Render the buses management page"""
    st.title("🚌 Bus Management")

    # Add Bus Form
    st.subheader("➕ Add New Bus")
    with st.form("add_bus_form"):
        col1, col2 = st.columns(2)

        with col1:
            bus_id = st.text_input("Bus ID", placeholder="e.g., B001")
            route = st.text_input("Route", placeholder="e.g., College to City Mall")
            departure = st.text_input("Departure Time", placeholder="YYYY-MM-DD HH:MM")

        with col2:
            total_seats = st.number_input("Total Seats", min_value=4, max_value=60, value=20)
            fare = st.number_input("Fare (₹)", min_value=0.0, value=50.0, step=5.0)

        submitted = st.form_submit_button("Add Bus", type="primary")

        if submitted:
            # Control Flow: Input validation
            if not all([bus_id, route, departure]):
                st.error("All fields are required!")
            elif bus_id in st.session_state.buses:
                st.error("Bus ID already exists!")
            else:
                # Add bus
                st.session_state.buses[bus_id] = Bus(bus_id, route, departure, 
                                                   int(total_seats), fare)
                save_session_data()
                st.success(f"Bus {bus_id} added successfully!")
                st.rerun()

    # Display Buses
    st.subheader("🚍 Available Buses")
    if st.session_state.buses:
        for bus in st.session_state.buses.values():
            available_seats = len(bus.available_seats())
            occupancy = bus.get_occupancy_rate()

            with st.expander(f"{bus.bid} - {bus.route} "
                           f"({available_seats}/{bus.total_seats} available)"):

                # Bus Information
                col1, col2 = st.columns([2, 1])

                with col1:
                    st.write(f"**Route:** {bus.route}")
                    st.write(f"**Departure:** {bus.departure}")
                    st.write(f"**Fare:** ₹{bus.fare}")
                    st.write(f"**Occupancy:** {occupancy:.1f}%")

                with col2:
                    st.progress(occupancy / 100)

                # Seat Map
                st.subheader("💺 Seat Map")
                st.text(bus.get_seat_map())

                # Available Seats List
                if bus.available_seats():
                    st.write(f"**Available Seats:** {', '.join(map(str, bus.available_seats()))}")
                else:
                    st.write("**Status:** FULLY BOOKED")
    else:
        st.info("No buses available yet")

def render_bookings_page():
    """Render the bookings management page"""
    st.title("📝 Booking Management")

    students = st.session_state.students
    buses = st.session_state.buses
    bookings = st.session_state.bookings

    # Make New Booking
    st.subheader("🎫 Make New Booking")

    if not students:
        st.warning("No students registered. Please add students first.")
        return

    if not buses:
        st.warning("No buses available. Please add buses first.")
        return

    with st.form("make_booking_form"):
        col1, col2, col3 = st.columns(3)

        with col1:
            selected_student = st.selectbox(
                "Select Student", 
                options=list(students.keys()),
                format_func=lambda x: f"{x} - {students[x].name}"
            )

        with col2:
            selected_bus = st.selectbox(
                "Select Bus",
                options=list(buses.keys()),
                format_func=lambda x: f"{x} - {buses[x].route}"
            )

        with col3:
            if selected_bus:
                available_seats = buses[selected_bus].available_seats()
                if available_seats:
                    selected_seat = st.selectbox("Select Seat", available_seats)
                else:
                    st.warning("No seats available")
                    selected_seat = None
            else:
                selected_seat = None

        submitted = st.form_submit_button("Make Booking", type="primary")

        if submitted and selected_seat:
            success, message = make_booking(selected_student, selected_bus, selected_seat,
                                          students, buses, bookings)
            if success:
                save_session_data()
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    # Display Existing Bookings
    st.subheader("📋 Existing Bookings")

    if bookings:
        # Filter options
        col1, col2 = st.columns(2)

        with col1:
            status_filter = st.selectbox(
                "Filter by Status",
                options=["All", "CONFIRMED", "CANCELLED", "RESCHEDULED"]
            )

        with col2:
            student_filter = st.selectbox(
                "Filter by Student",
                options=["All"] + list(students.keys())
            )

        # Apply filters
        filtered_bookings = bookings
        if status_filter != "All":
            filtered_bookings = {
                bid: booking for bid, booking in bookings.items()
                if booking.status == status_filter
            }

        if student_filter != "All":
            filtered_bookings = {
                bid: booking for bid, booking in filtered_bookings.items()
                if booking.sid == student_filter
            }

        # Display bookings
        for booking in sorted(filtered_bookings.values(), 
                            key=lambda x: x.booked_on, reverse=True):

            status_emoji = "✅" if booking.status == "CONFIRMED" else                           "🔄" if booking.status == "RESCHEDULED" else "❌"

            with st.expander(f"{status_emoji} {booking.bkid} - "
                           f"{students[booking.sid].name} - "
                           f"{buses[booking.bid].route}"):

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.write(f"**Booking ID:** {booking.bkid}")
                    st.write(f"**Student:** {students[booking.sid].name} ({booking.sid})")
                    st.write(f"**Bus:** {buses[booking.bid].route} ({booking.bid})")
                    st.write(f"**Seat Number:** {booking.seat_no}")
                    st.write(f"**Status:** {booking.status}")
                    st.write(f"**Booked On:** {booking.booked_on}")
                    st.write(f"**Fare:** ₹{buses[booking.bid].fare}")

                with col2:
                    if booking.status == "CONFIRMED":
                        if st.button("Cancel Booking", key=f"cancel_{booking.bkid}"):
                            success, message = cancel_booking(booking.bkid, buses, bookings)
                            if success:
                                save_session_data()
                                st.success(message)
                                st.rerun()
                            else:
                                st.error(message)
    else:
        st.info("No bookings made yet")

    # Reschedule Booking Section
    st.subheader("🔄 Reschedule Booking")

    confirmed_bookings = {bid: booking for bid, booking in bookings.items()
                         if booking.status == "CONFIRMED"}

    if confirmed_bookings:
        with st.form("reschedule_form"):
            col1, col2, col3 = st.columns(3)

            with col1:
                booking_to_reschedule = st.selectbox(
                    "Select Booking to Reschedule",
                    options=list(confirmed_bookings.keys()),
                    format_func=lambda x: f"{x} - {students[confirmed_bookings[x].sid].name}"
                )

            with col2:
                new_bus = st.selectbox(
                    "New Bus",
                    options=list(buses.keys()),
                    format_func=lambda x: f"{x} - {buses[x].route}"
                )

            with col3:
                if new_bus:
                    new_available_seats = buses[new_bus].available_seats()
                    if new_available_seats:
                        new_seat = st.selectbox("New Seat", new_available_seats)
                    else:
                        st.warning("No seats available")
                        new_seat = None
                else:
                    new_seat = None

            submitted = st.form_submit_button("Reschedule Booking", type="secondary")

            if submitted and new_seat:
                success, message = reschedule_booking(booking_to_reschedule, new_bus, new_seat,
                                                    buses, bookings)
                if success:
                    save_session_data()
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
    else:
        st.info("No confirmed bookings available for rescheduling")

# ════════════════════════════════════════════════════════════════════════════════
# MAIN APPLICATION
# ════════════════════════════════════════════════════════════════════════════════

def main():
    """Main Streamlit application"""

    # Page Configuration
    st.set_page_config(
        page_title="College Bus Booking System",
        page_icon="🚌",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Initialize session state
    initialize_session_state()

    # Header
    st.markdown("""
    <div style='text-align: center; padding: 1rem; background: linear-gradient(90deg, #1e3c72, #2a5298); color: white; border-radius: 10px; margin-bottom: 2rem;'>
        <h1>🚌 College Bus Booking System</h1>
        <p>Manage students, buses, and bookings with ease</p>
    </div>
    """, unsafe_allow_html=True)

    # Sidebar Navigation (Tuples for menu options)
    st.sidebar.title("🧭 Navigation")

    # Navigation menu using tuples
    MENU_OPTIONS: Tuple[str, ...] = ("Dashboard", "Students", "Buses", "Bookings")
    selected_page = st.sidebar.radio("Select Page", MENU_OPTIONS)

    # Route to appropriate page (Control Flow)
    if selected_page == "Dashboard":
        render_dashboard()
    elif selected_page == "Students":
        render_students_page()
    elif selected_page == "Buses":
        render_buses_page()
    elif selected_page == "Bookings":
        render_bookings_page()

    # Sidebar Information
    st.sidebar.markdown("---")
    st.sidebar.info("""
    **System Features:**
    ✅ Student Management
    ✅ Bus Management  
    ✅ Seat Booking
    ✅ Double-booking Prevention
    ✅ Cancellation & Rescheduling
    ✅ Real-time Seat Maps
    ✅ Data Persistence
    """)

    st.sidebar.markdown("---")
    st.sidebar.caption("© 2025 College Programming Department")

if __name__ == "__main__":
    main()
