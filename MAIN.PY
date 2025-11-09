# Import libraries
import requests  
import json     
import sys       
import os        
# Import libraries
from datetime import datetime
import os
from dotenv import load_dotenv
import cv2
import requests
import json
from PIL import Image

# Load environment variables from .env file
load_dotenv()

# Define main application class
class EquipmentBookingSystem:

    # Create function to store key info, mainly APIs, user details, and QR code location
    def __init__(self):
        # store our APIs from environment variables
        self.bookings_api = os.getenv('BOOKINGS_API')
        self.employee_api = os.getenv('EMPLOYEE_API')
        self.update_api = os.getenv('UPDATE_API')
        
        # store user details
        self.current_user = None      
        self.current_emp_id = None    
        
        # stores filepath to QR codes from environment variable
        self.qr_codes_dir = os.getenv('QR_CODES_DIR')
    
    def get_employee_data(self):
        """
        This function gets employee information from the database.
        It connects to the employee API and downloads the data.
        """
        try:
            # define api header
            headers = {
                'Accept': 'application/json',  
                'User-Agent': 'Equipment-Booking-System/1.0'  
            }
            
            # request api session
            session = requests.Session()
            
            # send get request to our get employee data api
            response = session.get(self.employee_api, headers=headers, timeout=20)
            
            # Check if the request was successful
            if response.status_code == 200:
                # put data into json file
                data = response.json()
                return data
            else:
                # if the connection was a failure, return none
                return None
                
        except:
            return None
    
    # check users details
    def check_user_login(self, name, emp_id):
       
        # run function to get employee data
        employee_data = self.get_employee_data()
        
        # If we couldn't get the data, login fails
        if not employee_data:
            return False
        
        # assign list of employees to employees variable
        if 'items' in employee_data:
            employees = employee_data['items']
        else:
            employees = employee_data
        
        # Check each employee to see if they match the login details
        for employee in employees:
            # Data formatting
            emp_id_match = str(employee.get('emp_id', '')).strip() == str(emp_id).strip()
            name_match = employee.get('name', '').lower().strip() == name.lower().strip()
            
            # If both the ID and name match, login is successful
            if emp_id_match and name_match:
                self.current_user = name      
                self.current_emp_id = emp_id  
                return True  # Login successful
        
        # If no match was found, login fails
        return False
    
    # this function gets our booking data
    def get_all_bookings(self):
        
        try:
            # Create api headers
            headers = {
                'Accept': 'application/json',
                'User-Agent': 'Equipment-Booking-System/1.0'
            }
            
            # Create api session 
            session = requests.Session()
            response = session.get(self.bookings_api, headers=headers, timeout=20)
            
            # If successful, return the data
            if response.status_code == 200:
                return response.json()
            else:
                return None
                
        except:
            return None
    
    # this function shows all booking data according to emp id
    def show_user_bookings(self, emp_id):
       
        # run our get bookings function
        bookings_data = self.get_all_bookings()
        
        # If we couldn't get bookings print error message.
        if not bookings_data:
            print("Unable to get bookings data.")
            return
        
        # Get bookings
        if 'items' in bookings_data:
            bookings = bookings_data['items']
        else:
            bookings = bookings_data
        
        # take users id and search bookings
        user_bookings = []
        for booking in bookings:
            # Check both uppercase and lowercase field names (database might use either)
            employee_id = booking.get('EMPLOYEE_ID') or booking.get('employee_id')
            if str(employee_id).strip() == str(emp_id).strip():
                user_bookings.append(booking)
        
        # print message if there are no bookings
        if not user_bookings:
            print(f"No bookings found for Employee ID: {emp_id}")
            return
        
        # print bookings
        print(f"\\=== Bookings for Employee ID: {emp_id} ===")
        print("-" * 80)
        
        for booking in user_bookings:
            
            print(f"Booking ID: {booking.get('BOOKING_ID') or booking.get('booking_id', 'N/A')}")
            print(f"Item ID: {booking.get('ITEM_ID') or booking.get('item_id', 'N/A')}")
            print(f"Date Booked: {booking.get('DATE_BOOKED') or booking.get('date_booked', 'N/A')}")
            print(f"Date Returned: {booking.get('DATE_RETURNED') or booking.get('date_returned') or 'Not Returned'}")
            print(f"Signed Out By: {booking.get('SIGHNED_OUT_BY') or booking.get('sighned_out_by', 'N/A')}")
            print(f"Approval Employee ID: {booking.get('APROVAL_EMPLOYEE_ID') or booking.get('aproval_employee_id', 'N/A')}")
            print(f"Quantity: {booking.get('QUANTITY') or booking.get('quantity', 'N/A')}")
            print("-" * 40)
    
    # create qr scanning function 
    def scan_qr_code_with_camera(self):
 
        print("please scan your qr code")
        print("Press 'q' on your keyboard to stop scanning.")
        
        # start up device camera
        camera = cv2.VideoCapture(0)
        # create a qr code detector using open cv 
        qr_detector = cv2.QRCodeDetector()
        
        # check if camera works
        if not camera.isOpened():
            print("camera not available")
            return None
        
        try:
            # create loop to capture camera feed
            while True:
                # Take a picture from the camera
                success, picture = camera.read()
                if not success:
                    print("Cannot take picture from camera.")
                    break
                
                # show the camera to user
                cv2.imshow('QR Code Scanner - Press q to quit', picture)
                
                # attempt to find and read QR codes in the picture
                qr_data, corners, binary_qr = qr_detector.detectAndDecode(picture)
                
                # if qr code is captured we close the camera
                if corners is not None and qr_data:
                    print(f"QR Code found: {qr_data}")
                    
                    camera.release()
                    cv2.destroyAllWindows()
                    return qr_data.strip()  
                
                # monitors to see if user quits
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
            camera.release()
            cv2.destroyAllWindows()
            return None
            
        except Exception as error:
            print(f"Camera error: {error}")
            camera.release()
            cv2.destroyAllWindows()
            return None
    
    # checks the qr code
    def check_qr_employee(self, scanned_name):
       # get employee data from previous function
        employee_data = self.get_employee_data()
        if not employee_data:
            return False, None
        
        employees = employee_data.get('items', [])
        
        # check each employee to see if the name matches from qr code
        for employee in employees:
            if employee.get('name', '').lower().strip() == scanned_name.lower().strip():
                return True, employee  
        
        return False, None  
    
    # this function uses our put API to update the return date of a booking
    # now also sets IN_USE to 'no'
    def update_return_date(self, booking_id):
 
        # get todays date
        today_date = datetime.now().strftime("%Y-%m-%d")
        
        try:
            # format data
            update_info = {
                "BOOKING_ID": int(booking_id),    
                "DATE_RETURNED": today_date,
                "IN_USE": "no"   # set the equipment as returned
            }
            
            # api prerequisites
            headers = {
                'Content-Type': 'application/json', 
                'Accept': 'application/json',
                'User-Agent': 'Equipment-Booking-System/1.0'
            }
            
            session = requests.Session()
            response = session.put(self.update_api, json=update_info, headers=headers, timeout=20)
            
            # check if the update was successful
            if response.status_code == 200:
                print(f"Successfully updated booking {booking_id} with return date: {today_date} and IN_USE set to 'no'")
                return True
            else:
                print(f"Error updating booking {booking_id}: {response.status_code} - {response.text}")
                return False
            
        except requests.exceptions.Timeout:
            print(f"Connection timeout. Unable to update booking {booking_id}")
            return False
        except Exception as error:
            print(f"Error updating booking: {error}")
            return False
        except ValueError:
            print(f"Invalid booking ID: {booking_id}. Please enter a valid number.")
            return False
    
    # create function to show menu
    def show_main_menu(self):
        print("\\=== Equipment Booking System ===")
        print("1. View Your Bookings")
        print("2. Return Equipment ")
        print("3. Exit")
        print("-" * 37)
    
    # this is the function that controls the program logic
    def start_program(self):

        print("=== Equipment Booking System ===")
        print("Welcome! Please log in to continue.")
        print()
        
        # User login process
        while True:
            # user inputs name and employee id
            name = input("Enter your name: ").strip()
            emp_id = input("Enter your employee ID: ").strip()
            
            if not name or not emp_id:
                print("Please enter both name and employee ID.")
                continue
            
            # check if details are correct
            print("Checking login details...")
            if self.check_user_login(name, emp_id):
                print("ACCESS GRANTED")
                break  
            else:
                print("CHECK LOGIN DETAILS")
                
                try_again = input("Would you like to try again? (y/n): ").strip().lower()
                if try_again != 'y':
                    print("Goodbye!")
                    return  
        
        # main menu
        while True:
            # Show the menu options
            self.show_main_menu()
            choice = input("Select an option (1-3): ").strip()
            
            if choice == "1":
                
                emp_id_input = input("Enter employee number to view bookings: ").strip()
                if emp_id_input:
                    self.show_user_bookings(emp_id_input)
                else:
                    print("Please enter a valid employee number.")
            
            elif choice == "2":
               
                print("\\n=== QR Code Authentication Required ===")
                
                scanned_data = self.scan_qr_code_with_camera()
                
                if scanned_data:
                    is_valid, employee = self.check_qr_employee(scanned_data)
                    if is_valid and employee:
                        print("ACCESS GRANTED")
                        print(f"Welcome, {employee.get('name')}!")
                        
                        booking_id = input("Enter booking ID to update return date: ").strip()
                        if booking_id:
                            print(f"Updating return date for booking {booking_id}...")
                            self.update_return_date(booking_id)
                        else:
                            print("Please enter a valid booking ID.")
                    else:
                        print("ACCESS DENIED - QR code not recognized")
                else:
                    print("QR code scanning cancelled or failed.")
            
            elif choice == "3":
                
                print("Thank you for using Equipment Booking System. Goodbye!")
                break 
            
            else:
                
                print("Invalid option. Please select 1, 2, or 3.")
            
            input("\\nPress Enter to continue...")


if __name__ == "__main__":
    app = EquipmentBookingSystem()
    app.start_program()
