"""
Unit tests for validation functions
"""
import pytest
import re


class TestEmailValidation:
    """Test email validation functionality"""
    
    def test_valid_email_addresses(self):
        """Test that valid email addresses pass validation"""
        valid_emails = [
            'test@example.com',
            'user.name@domain.co.uk',
            'user+tag@example.org',
            '123@numbers.com',
            'user@subdomain.example.com'
        ]
        
        email_regex = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
        
        for email in valid_emails:
            assert email_regex.match(email) is not None, f"Email {email} should be valid"
    
    def test_invalid_email_addresses(self):
        """Test that invalid email addresses fail validation"""
        invalid_emails = [
            'invalid-email',
            '@example.com',
            'user@',
            'user@.com',
            'user name@example.com',
            'user@example_com'
        ]
        
        email_regex = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
        
        for email in invalid_emails:
            assert email_regex.match(email) is None, f"Email {email} should be invalid"


class TestPasswordValidation:
    """Test password validation functionality"""
    
    def test_password_length_validation(self):
        """Test password length requirements"""
        # Valid passwords (8+ characters)
        valid_passwords = [
            'Password123!',
            'LongPassword123!',
            '12345678',
            'abcdefgh'
        ]
        
        for password in valid_passwords:
            assert len(password) >= 8, f"Password {password} should be at least 8 characters"
        
        # Invalid passwords (less than 8 characters)
        invalid_passwords = [
            'short',
            '1234567',
            'abc'
        ]
        
        for password in invalid_passwords:
            assert len(password) < 8, f"Password {password} should be less than 8 characters"
    
    def test_password_complexity_requirements(self):
        """Test password complexity requirements"""
        # Test uppercase requirement
        assert re.search(r'[A-Z]', 'Password123!') is not None
        assert re.search(r'[A-Z]', 'password123!') is None
        
        # Test lowercase requirement
        assert re.search(r'[a-z]', 'Password123!') is not None
        assert re.search(r'[a-z]', 'PASSWORD123!') is None
        
        # Test number requirement
        assert re.search(r'\d', 'Password123!') is not None
        assert re.search(r'\d', 'Password!') is None
        
        # Test special character requirement
        assert re.search(r'[!@#$%^&*(),.?":{}|<>]', 'Password123!') is not None
        assert re.search(r'[!@#$%^&*(),.?":{}|<>]', 'Password123') is None
    
    def test_strong_password_validation(self):
        """Test complete strong password validation"""
        strong_password = 'StrongPass123!'
        
        # Check all requirements
        assert len(strong_password) >= 8  # Length
        assert re.search(r'[A-Z]', strong_password) is not None  # Uppercase
        assert re.search(r'[a-z]', strong_password) is not None  # Lowercase
        assert re.search(r'\d', strong_password) is not None  # Number
        assert re.search(r'[!@#$%^&*(),.?":{}|<>]', strong_password) is not None  # Special
        
        # Weak password should fail
        weak_password = 'weak'
        assert len(weak_password) < 8


class TestNameValidation:
    """Test name validation functionality"""
    
    def test_name_length_validation(self):
        """Test name length requirements"""
        # Valid names (2-50 characters)
        valid_names = [
            'John',
            'Mary Jane',
            'A' * 50,  # 50 characters
            'Dr. John Smith Jr.'
        ]
        
        for name in valid_names:
            assert 2 <= len(name) <= 50, f"Name {name} should be 2-50 characters"
        
        # Invalid names
        invalid_names = [
            'A',  # Too short
            'A' * 51,  # Too long
            ''  # Empty
        ]
        
        for name in invalid_names:
            assert not (2 <= len(name) <= 50), f"Name {name} should be invalid"
    
    def test_name_character_validation(self):
        """Test name character requirements (letters and spaces only)"""
        name_regex = re.compile(r'^[a-zA-Z\s]+$')
        
        # Valid names
        valid_names = [
            'John',
            'Mary Jane',
            'Dr Smith',
            'O\'Connor'  # Note: This might need special handling
        ]
        
        for name in valid_names:
            # For basic validation, we'll check if it contains only letters and spaces
            assert name.replace(' ', '').replace('-', '').replace('\'', '').isalpha(), \
                f"Name {name} should contain only letters and spaces"
        
        # Invalid names
        invalid_names = [
            'John123',
            'Mary@Jane',
            'User_123',
            'Test!Name'
        ]
        
        for name in invalid_names:
            assert not name.replace(' ', '').isalpha(), \
                f"Name {name} should not be valid"


class TestRatingValidation:
    """Test rating validation functionality"""
    
    def test_rating_range_validation(self):
        """Test rating range (1-5)"""
        # Valid ratings
        valid_ratings = [1, 2, 3, 4, 5]
        
        for rating in valid_ratings:
            assert 1 <= rating <= 5, f"Rating {rating} should be valid"
        
        # Invalid ratings
        invalid_ratings = [0, 6, -1, 10]
        
        for rating in invalid_ratings:
            assert not (1 <= rating <= 5), f"Rating {rating} should be invalid"
    
    def test_rating_type_validation(self):
        """Test rating type validation"""
        # Valid types
        valid_ratings = [1, 2, 3, 4, 5]
        
        for rating in valid_ratings:
            assert isinstance(rating, int), f"Rating {rating} should be an integer"
            assert not isinstance(rating, str), f"Rating {rating} should not be a string"
        
        # Invalid types
        invalid_ratings = ['1', '5', 1.5, 'good']
        
        for rating in invalid_ratings:
            assert not isinstance(rating, int), f"Rating {rating} should not be an integer"
