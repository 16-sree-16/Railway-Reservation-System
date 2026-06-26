# railway_system.py
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import heapq
from collections import defaultdict
import json
import hashlib

class Train:
    """Train class representing railway train"""
    
    def __init__(self, train_id: str, name: str, source: str, destination: str,
                 total_seats: int, available_seats: int, departure_time: datetime,
                 arrival_time: datetime):
        self.train_id = train_id
        self.name = name
        self.source = source
        self.destination = destination
        self.total_seats = total_seats
        self.available_seats = available_seats
        self.departure_time = departure_time
        self.arrival_time = arrival_time
        self.stations = []
        self.prices = {}
        
    def add_route(self, stations: List[Dict]):
        """Add route with station details and prices"""
        self.stations = stations
    
    def check_availability(self, source: str, destination: str, date: datetime) -> int:
        """Check seat availability between stations"""
        if self.available_seats > 0:
            return self.available_seats
        return 0
    
    def book_seats(self, num_seats: int) -> bool:
        """Book seats if available"""
        if self.available_seats >= num_seats:
            self.available_seats -= num_seats
            return True
        return False

class User:
    """User class for railway system"""
    
    def __init__(self, user_id: str, name: str, email: str, phone: str):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.phone = phone
        self.booking_history = []
        
    def make_booking(self, train: Train, source: str, destination: str,
                     num_seats: int, date: datetime) -> 'Booking':
        """Create a booking"""
        if train.book_seats(num_seats):
            booking = Booking(
                booking_id=f"BK{datetime.now().strftime('%Y%m%d%H%M%S')}",
                user=self,
                train=train,
                source=source,
                destination=destination,
                num_seats=num_seats,
                booking_date=datetime.now(),
                travel_date=date
            )
            self.booking_history.append(booking)
            return booking
        return None
    
    def cancel_booking(self, booking_id: str) -> bool:
        """Cancel a booking"""
        for booking in self.booking_history:
            if booking.booking_id == booking_id and not booking.cancelled:
                booking.cancel()
                booking.train.available_seats += booking.num_seats
                return True
        return False

class Booking:
    """Booking class representing ticket booking"""
    
    def __init__(self, booking_id: str, user: User, train: Train,
                 source: str, destination: str, num_seats: int,
                 booking_date: datetime, travel_date: datetime):
        self.booking_id = booking_id
        self.user = user
        self.train = train
        self.source = source
        self.destination = destination
        self.num_seats = num_seats
        self.booking_date = booking_date
        self.travel_date = travel_date
        self.cancelled = False
        self.booking_time = datetime.now()
        self.price = self._calculate_price()
        
    def _calculate_price(self) -> float:
        """Calculate ticket price based on distance and class"""
        base_price = 500  # Base price per seat
        distance_factor = len(self.train.stations) * 100
        return base_price * self.num_seats + distance_factor
    
    def cancel(self):
        """Cancel the booking"""
        self.cancelled = True
        
    def get_details(self) -> Dict:
        """Get booking details"""
        return {
            'booking_id': self.booking_id,
            'train': self.train.name,
            'source': self.source,
            'destination': self.destination,
            'seats': self.num_seats,
            'price': self.price,
            'travel_date': self.travel_date.strftime('%Y-%m-%d %H:%M'),
            'status': 'Cancelled' if self.cancelled else 'Confirmed'
        }

class RailwaySystem:
    """Main railway system with DSA implementations"""
    
    def __init__(self):
        self.trains = {}  # Dictionary for O(1) train lookup
        self.users = {}   # Dictionary for O(1) user lookup
        self.bookings = {}  # Dictionary for O(1) booking lookup
        self.route_graph = defaultdict(list)  # Graph for shortest path
        self.booking_queue = []  # Priority queue for bookings
        self.booking_counter = 1
        
    def add_train(self, train: Train):
        """Add train to system"""
        self.trains[train.train_id] = train
        
    def add_user(self, user: User):
        """Add user to system"""
        self.users[user.user_id] = user
        
    def add_route(self, station1: str, station2: str, distance: int):
        """Add route to graph for shortest path"""
        self.route_graph[station1].append((station2, distance))
        self.route_graph[station2].append((station1, distance))
    
    def find_shortest_path(self, source: str, destination: str) -> Tuple[List[str], int]:
        """Find shortest path using Dijkstra's algorithm"""
        if source not in self.route_graph or destination not in self.route_graph:
            return None, float('inf')
        
        # Dijkstra's algorithm
        distances = {node: float('inf') for node in self.route_graph}
        distances[source] = 0
        previous = {node: None for node in self.route_graph}
        pq = [(0, source)]
        
        while pq:
            current_dist, current = heapq.heappop(pq)
            
            if current == destination:
                break
            
            if current_dist > distances[current]:
                continue
            
            for neighbor, weight in self.route_graph[current]:
                distance = current_dist + weight
                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    previous[neighbor] = current
                    heapq.heappush(pq, (distance, neighbor))
        
        # Reconstruct path
        path = []
        current = destination
        while current is not None:
            path.append(current)
            current = previous[current]
        path.reverse()
        
        if distances[destination] == float('inf'):
            return None, float('inf')
        
        return path, distances[destination]
    
    def search_trains(self, source: str, destination: str, 
                     travel_date: datetime) -> List[Train]:
        """Search available trains using hashtable"""
        available_trains = []
        for train_id, train in self.trains.items():
            if (train.source == source and train.destination == destination and
                train.available_seats > 0):
                # Check if train operates on that date
                available_trains.append(train)
        return available_trains
    
    def book_ticket(self, user_id: str, train_id: str, source: str,
                   destination: str, num_seats: int, travel_date: datetime) -> Optional[Booking]:
        """Book a ticket with priority queue handling"""
        user = self.users.get(user_id)
        train = self.trains.get(train_id)
        
        if not user or not train:
            return None
        
        # Check availability
        if train.available_seats < num_seats:
            return None
        
        # Create booking
        booking = user.make_booking(train, source, destination, num_seats, travel_date)
        if booking:
            # Add to priority queue based on booking time
            self.booking_counter += 1
            heapq.heappush(self.booking_queue, 
                          (booking.booking_date, self.booking_counter, booking))
            self.bookings[booking.booking_id] = booking
            return booking
        return None
    
    def process_waiting_list(self):
        """Process waiting list from priority queue"""
        while self.booking_queue:
            _, _, booking = heapq.heappop(self.booking_queue)
            if booking.cancelled:
                continue
            # Process confirmed bookings
            print(f"Processing booking: {booking.booking_id}")
    
    def get_user_bookings(self, user_id: str) -> List[Booking]:
        """Get all bookings for a user"""
        user = self.users.get(user_id)
        if not user:
            return []
        return user.booking_history
    
    def cancel_booking(self, booking_id: str) -> bool:
        """Cancel a booking"""
        booking = self.bookings.get(booking_id)
        if not booking or booking.cancelled:
            return False
        
        # Find user and cancel
        for user in self.users.values():
            if user.cancel_booking(booking_id):
                # Update train seats
                booking.train.available_seats += booking.num_seats
                return True
        return False
    
    def get_route_details(self, source: str, destination: str) -> Dict:
        """Get route details with shortest path"""
        path, distance = self.find_shortest_path(source, destination)
        if path:
            return {
                'path': ' -> '.join(path),
                'distance': distance,
                'stations': path
            }
        return {'error': 'Route not found'}

# Advanced Data Structures Implementation
class SegmentTree:
    """Segment tree for range queries on seat availability"""
    
    def __init__(self, data):
        self.n = len(data)
        self.tree = [0] * (4 * self.n)
        self.build(data, 0, 0, self.n - 1)
    
    def build(self, data, node, start, end):
        if start == end:
            self.tree[node] = data[start]
        else:
            mid = (start + end) // 2
            self.build(data, 2*node+1, start, mid)
            self.build(data, 2*node+2, mid+1, end)
            self.tree[node] = self.tree[2*node+1] + self.tree[2*node+2]
    
    def query(self, l, r):
        return self._query(0, 0, self.n-1, l, r)
    
    def _query(self, node, start, end, l, r):
        if r < start or end < l:
            return 0
        if l <= start and end <= r:
            return self.tree[node]
        mid = (start + end) // 2
        left = self._query(2*node+1, start, mid, l, r)
        right = self._query(2*node+2, mid+1, end, l, r)
        return left + right
    
    def update(self, idx, value):
        self._update(0, 0, self.n-1, idx, value)
    
    def _update(self, node, start, end, idx, value):
        if start == end:
            self.tree[node] = value
        else:
            mid = (start + end) // 2
            if idx <= mid:
                self._update(2*node+1, start, mid, idx, value)
            else:
                self._update(2*node+2, mid+1, end, idx, value)
            self.tree[node] = self.tree[2*node+1] + self.tree[2*node+2]

# Railway System Demo
def railway_system_demo():
    """Demonstrate Railway Reservation System"""
    system = RailwaySystem()
    
    print("="*50)
    print("RAILWAY RESERVATION SYSTEM")
    print("="*50)
    
    # Add sample trains
    train1 = Train("TR001", "Rajdhani Express", "Delhi", "Mumbai", 100, 100,
                   datetime.now(), datetime.now() + timedelta(hours=8))
    
    train2 = Train("TR002", "Shatabdi Express", "Delhi", "Chennai", 80, 80,
                   datetime.now(), datetime.now() + timedelta(hours=12))
    
    system.add_train(train1)
    system.add_train(train2)
    
    # Add sample routes
    system.add_route("Delhi", "Jaipur", 300)
    system.add_route("Jaipur", "Mumbai", 800)
    system.add_route("Delhi", "Mumbai", 1100)
    system.add_route("Delhi", "Chennai", 1600)
    
    # Create sample user
    user = User("U001", "John Doe", "john@email.com", "9876543210")
    system.add_user(user)
    
    while True:
        print("\n1. Search Trains")
        print("2. Book Ticket")
        print("3. View Bookings")
        print("4. Cancel Booking")
        print("5. Find Shortest Route")
        print("6. Show Available Seats")
        print("7. Exit")
        
        choice = input("\nEnter choice: ")
        
        if choice == '1':
            source = input("Source station: ")
            destination = input("Destination station: ")
            date_str = input("Travel date (YYYY-MM-DD): ")
            travel_date = datetime.strptime(date_str, "%Y-%m-%d")
            
            trains = system.search_trains(source, destination, travel_date)
            if trains:
                print("\nAvailable Trains:")
                for train in trains:
                    print(f"  {train.train_id}: {train.name}")
                    print(f"    Seats available: {train.available_seats}")
                    print(f"    Departure: {train.departure_time}")
            else:
                print("No trains available")
        
        elif choice == '2':
            try:
                train_id = input("Train ID: ")
                source = input("Source: ")
                destination = input("Destination: ")
                num_seats = int(input("Number of seats: "))
                date_str = input("Travel date (YYYY-MM-DD): ")
                travel_date = datetime.strptime(date_str, "%Y-%m-%d")
                
                booking = system.book_ticket("U001", train_id, source, 
                                            destination, num_seats, travel_date)
                if booking:
                    print(f"Booking confirmed! Booking ID: {booking.booking_id}")
                    print(f"Total price: ₹{booking.price}")
                else:
                    print("Booking failed! Train might be full.")
            except Exception as e:
                print(f"Error: {e}")
        
        elif choice == '3':
            bookings = system.get_user_bookings("U001")
            if bookings:
                print("\nYour Bookings:")
                for booking in bookings:
                    details = booking.get_details()
                    print(f"  {details['booking_id']}: {details['train']}")
                    print(f"    {details['source']} -> {details['destination']}")
                    print(f"    Seats: {details['seats']}, Status: {details['status']}")
            else:
                print("No bookings found")
        
        elif choice == '4':
            booking_id = input("Booking ID to cancel: ")
            if system.cancel_booking(booking_id):
                print("Booking cancelled successfully!")
            else:
                print("Booking not found or already cancelled")
        
        elif choice == '5':
            source = input("Source station: ")
            destination = input("Destination station: ")
            route_info = system.get_route_details(source, destination)
            if 'error' in route_info:
                print(route_info['error'])
            else:
                print(f"Shortest path: {route_info['path']}")
                print(f"Total distance: {route_info['distance']} km")
                print(f"Stations: {', '.join(route_info['stations'])}")
        
        elif choice == '6':
            train_id = input("Train ID: ")
            train = system.trains.get(train_id)
            if train:
                print(f"Train: {train.name}")
                print(f"Available seats: {train.available_seats}")
                print(f"Total seats: {train.total_seats}")
            else:
                print("Train not found")
        
        elif choice == '7':
            print("Thank you for using Railway Reservation System!")
            break

if __name__ == "__main__":
    railway_system_demo()