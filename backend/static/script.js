/* ============================================
   EXAM HALL NAVIGATION SYSTEM - JAVASCRIPT
   Handles navigation, search, and interactivity
   ============================================ */

// === STUDENT DATABASE ===
// Dummy data for demonstration
const studentsDatabase = [
    {
        registerNumber: "21CS001",
        name: "Arun Kumar",
        block: "Block A",
        floor: "Ground Floor",
        room: "A101",
        seat: "15",
        exam: "DataStructures",
        directions: "Enter main gate → Turn right → Block A is the first building → Enter ground floor → Room A101 on the left corridor"
    },
    {
        registerNumber: "21CS002",
        name: "Priya Sharma",
        block: "Block A",
        floor: "Ground Floor",
        room: "A102",
        seat: "23",
        exam: "DataStructures",
        directions: "Enter main gate → Turn right → Block A is the first building → Enter ground floor → Room A102 on the right corridor"
    },
    {
        registerNumber: "21CS003",
        name: "Rahul Verma",
        block: "Block B",
        floor: "First Floor",
        room: "B201",
        seat: "8",
        exam: "Algorithms",
        directions: "Enter main gate → Walk straight → Block B is on the left → Take stairs/lift to first floor → Room B201 is straight ahead"
    },
    {
        registerNumber: "21CS004",
        name: "Sneha Patel",
        block: "Block B",
        floor: "First Floor",
        room: "B202",
        seat: "12",
        exam: "Algorithms",
        directions: "Enter main gate → Walk straight → Block B is on the left → Take stairs/lift to first floor → Room B202 is on the right"
    },
    {
        registerNumber: "21CS005",
        name: "Vikram Singh",
        block: "Block C",
        floor: "Second Floor",
        room: "C301",
        seat: "5",
        exam: "DBMS",
        directions: "Enter main gate → Turn left → Block C (Library Block) → Take stairs to second floor → Room C301 is the first room"
    },
    {
        registerNumber: "21EC001",
        name: "Kavya Reddy",
        block: "Block A",
        floor: "Ground Floor",
        room: "A103",
        seat: "30",
        exam: "Networks",
        directions: "Enter main gate → Turn right → Block A is the first building → Enter ground floor → Room A103 on the left corridor"
    },
    {
        registerNumber: "21EC002",
        name: "Arjun Nair",
        block: "Block A",
        floor: "Ground Floor",
        room: "A104",
        seat: "45",
        exam: "Networks",
        directions: "Enter main gate → Turn right → Block A is the first building → Enter ground floor → Room A104 on the right corridor"
    },
    {
        registerNumber: "21ME001",
        name: "Deepak Joshi",
        block: "Block B",
        floor: "First Floor",
        room: "B203",
        seat: "18",
        exam: "OS",
        directions: "Enter main gate → Walk straight → Block B is on the left → Take stairs/lift to first floor → Room B203 is on the left"
    },
    {
        registerNumber: "21ME002",
        name: "Ananya Das",
        block: "Block B",
        floor: "First Floor",
        room: "B204",
        seat: "27",
        exam: "OS",
        directions: "Enter main gate → Walk straight → Block B is on the left → Take stairs/lift to first floor → Room B204 is at the end"
    },
    {
        registerNumber: "21IT001",
        name: "Rohan Gupta",
        block: "Block C",
        floor: "Second Floor",
        room: "C302",
        seat: "9",
        exam: "ML",
        directions: "Enter main gate → Turn left → Block C (Library Block) → Take stairs to second floor → Room C302 is next to C301"
    },
    {
        registerNumber: "21IT002",
        name: "Meera Iyer",
        block: "Block C",
        floor: "Second Floor",
        room: "C303",
        seat: "14",
        exam: "ML",
        directions: "Enter main gate → Turn left → Block C (Library Block) → Take stairs to second floor → Room C303 in the middle corridor"
    },
    {
        registerNumber: "21CS006",
        name: "Karthik Menon",
        block: "Block C",
        floor: "Second Floor",
        room: "C304",
        seat: "55",
        exam: "DataStructures",
        directions: "Enter main gate → Turn left → Block C (Library Block) → Take stairs to second floor → Room C304 (Large Hall) at the end"
    },
    {
        registerNumber: "21CS007",
        name: "Divya Krishnan",
        block: "Block A",
        floor: "Ground Floor",
        room: "A101",
        seat: "8",
        exam: "DBMS",
        directions: "Enter main gate → Turn right → Block A is the first building → Enter ground floor → Room A101 on the left corridor"
    },
    {
        registerNumber: "21EC003",
        name: "Sanjay Pillai",
        block: "Block B",
        floor: "First Floor",
        room: "B201",
        seat: "22",
        exam: "Networks",
        directions: "Enter main gate → Walk straight → Block B is on the left → Take stairs/lift to first floor → Room B201 is straight ahead"
    },
    {
        registerNumber: "21ME003",
        name: "Pooja Desai",
        block: "Block C",
        floor: "Second Floor",
        room: "C301",
        seat: "31",
        exam: "Algorithms",
        directions: "Enter main gate → Turn left → Block C (Library Block) → Take stairs to second floor → Room C301 is the first room"
    }
];

// === DOM ELEMENTS ===
let currentPage = 'landing';
let currentBlock = 'A';
let selectedRoom = null;

// === INITIALIZATION ===
document.addEventListener('DOMContentLoaded', function() {
    initializeNavigation();
    initializeRoleSelection();
    initializeSearchForm();
    initializeContactForm();
    initializeMapControls();
    initializeViewOnMap();
});

// === NAVIGATION SYSTEM ===
function initializeNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    const navToggle = document.getElementById('navToggle');
    const navMenu = document.getElementById('navMenu');
    
    // Handle navigation link clicks
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const page = this.getAttribute('data-page');
            navigateToPage(page);
            
            // Close mobile menu
            navMenu.classList.remove('active');
            
            // Update active link
            navLinks.forEach(l => l.classList.remove('active'));
            this.classList.add('active');
        });
    });
    
    // Handle mobile menu toggle
    navToggle.addEventListener('click', function() {
        navMenu.classList.toggle('active');
    });
    
    // Close menu when clicking outside
    document.addEventListener('click', function(e) {
        if (!navToggle.contains(e.target) && !navMenu.contains(e.target)) {
            navMenu.classList.remove('active');
        }
    });
}

function navigateToPage(pageName) {
    // Hide all pages
    const pages = document.querySelectorAll('.page');
    pages.forEach(page => {
        page.classList.remove('active');
    });
    
    // Show selected page
    const selectedPage = document.getElementById(pageName);
    if (selectedPage) {
        selectedPage.classList.add('active');
        currentPage = pageName;
        
        // Scroll to top
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
}

// === ROLE SELECTION (Landing Page) ===
function initializeRoleSelection() {
    const roleCards = document.querySelectorAll('.role-card');
    
    roleCards.forEach(card => {
        card.addEventListener('click', function() {
            const role = this.getAttribute('data-role');
            
            if (role === 'student') {
                // Navigate to search page
                navigateToPage('search');
                updateNavActive('search');
            } else if (role === 'admin') {
                // Show admin message (since this is a student-focused demo)
                showAdminMessage();
            }
        });
    });
}

function showAdminMessage() {
    const modal = document.createElement('div');
    modal.className = 'modal active';
    modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-icon success">
                <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
                    <rect x="12" y="14" width="24" height="20" rx="2" stroke="currentColor" stroke-width="3"/>
                    <path d="M18 14V11C18 9.89543 18.8954 9 20 9H28C29.1046 9 30 9.89543 30 11V14" stroke="currentColor" stroke-width="3"/>
                </svg>
            </div>
            <h3>Admin Portal</h3>
            <p>Admin functionality is coming soon. This demo focuses on the student experience.</p>
            <button class="btn btn-primary" onclick="this.closest('.modal').remove()">Got it</button>
        </div>
    `;
    document.body.appendChild(modal);
}

function updateNavActive(pageName) {
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('data-page') === pageName) {
            link.classList.add('active');
        }
    });
}

// === SEARCH FUNCTIONALITY ===
function initializeSearchForm() {
    const searchForm = document.getElementById('searchForm');
    
    searchForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        const registerNumber = document.getElementById('registerNumber').value.trim().toUpperCase();
        
        if (!registerNumber) {
            showErrorModal('Please fill in all fields');
            return;
        }
        
        // Search for student
        const student = studentsDatabase.find(s => 
            s.registerNumber === registerNumber 
        );
        
        if (student) {
            saveRecentSearch(registerNumber);
            displayResult(student);
        } else {
            showErrorModal('Student not found for this exam. Please check your register number and selected exam.');
        }
    });
}

function displayResult(student) {
    // Show result container
    const resultContainer = document.getElementById('resultContainer');
    resultContainer.classList.add('visible');
    
    // Populate result data
    document.getElementById('studentName').textContent = student.name;
    document.getElementById('blockName').textContent = student.block;
    document.getElementById('floorNumber').textContent = student.floor;
    document.getElementById('roomNumber').textContent = student.room;
    document.getElementById('seatNumber').textContent = student.seat;
    document.getElementById('directions').textContent = student.directions;
    
    // Store for map view
    selectedRoom = student.room;
    
    // Smooth scroll to result
    resultContainer.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// === VIEW ON MAP FUNCTIONALITY ===
function initializeViewOnMap() {
    const viewOnMapBtn = document.getElementById('viewOnMap');
    
    viewOnMapBtn.addEventListener('click', function() {
        if (!selectedRoom) return;
        
        // Determine which block
        const blockLetter = selectedRoom.charAt(0);
        
        // Navigate to map page
        navigateToPage('map');
        updateNavActive('map');
        
        // Switch to correct block
        switchBlock(blockLetter);
        
        // Highlight the room
        setTimeout(() => {
            highlightRoom(selectedRoom);
        }, 100);
    });
}

// === MAP CONTROLS ===
function initializeMapControls() {
    const mapButtons = document.querySelectorAll('.map-btn');
    
    mapButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const block = this.getAttribute('data-block');
            switchBlock(block);
            
            // Update active button
            mapButtons.forEach(b => b.classList.remove('active'));
            this.classList.add('active');
        });
    });
    
    // Add room click handlers
    const rooms = document.querySelectorAll('.room');
    rooms.forEach(room => {
        room.addEventListener('click', function() {
            const roomNumber = this.getAttribute('data-room');
            highlightRoom(roomNumber);
        });
    });
}

function switchBlock(blockLetter) {
    // Hide all floor maps
    const floorMaps = document.querySelectorAll('.floor-map');
    floorMaps.forEach(map => map.classList.remove('active'));
    
    // Show selected block
    const selectedMap = document.getElementById('mapBlock' + blockLetter);
    if (selectedMap) {
        selectedMap.classList.add('active');
        currentBlock = blockLetter;
    }
    
    // Update button states
    const mapButtons = document.querySelectorAll('.map-btn');
    mapButtons.forEach(btn => {
        btn.classList.remove('active');
        if (btn.getAttribute('data-block') === blockLetter) {
            btn.classList.add('active');
        }
    });
}

function highlightRoom(roomNumber) {
    // Remove all highlights
    const rooms = document.querySelectorAll('.room');
    rooms.forEach(room => room.classList.remove('highlighted'));
    
    // Highlight selected room
    const targetRoom = document.querySelector(`[data-room="${roomNumber}"]`);
    if (targetRoom) {
        targetRoom.classList.add('highlighted');
        targetRoom.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
}

// === CONTACT FORM ===
function initializeContactForm() {
    const contactForm = document.getElementById('contactForm');
    
    contactForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        const name = document.getElementById('contactName').value.trim();
        const email = document.getElementById('contactEmail').value.trim();
        const subject = document.getElementById('contactSubject').value;
        const message = document.getElementById('contactMessage').value.trim();
        
        if (!name || !email || !subject || !message) {
            showErrorModal('Please fill in all fields');
            return;
        }
        
        // Simulate sending message
        console.log('Contact Form Submitted:', { name, email, subject, message });
        
        // Show success modal
        showSuccessModal();
        
        // Reset form
        contactForm.reset();
    });
}

// === MODAL FUNCTIONS ===
function showSuccessModal() {
    const modal = document.getElementById('successModal');
    modal.classList.add('active');
}

function showErrorModal(message) {
    const modal = document.getElementById('errorModal');
    const errorMessage = document.getElementById('errorMessage');
    errorMessage.textContent = message;
    modal.classList.add('active');
}

function closeModal() {
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => modal.classList.remove('active'));
}

// Close modal on outside click
document.addEventListener('click', function(e) {
    if (e.target.classList.contains('modal')) {
        closeModal();
    }
});

// === KEYBOARD SHORTCUTS ===
document.addEventListener('keydown', function(e) {
    // ESC to close modals
    if (e.key === 'Escape') {
        closeModal();
    }
    
    // Ctrl/Cmd + K to focus search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        navigateToPage('search');
        updateNavActive('search');
        document.getElementById('registerNumber').focus();
    }
});

// === SMOOTH SCROLL FOR ANCHOR LINKS ===
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({ behavior: 'smooth' });
        }
    });
});

// === SCROLL ANIMATIONS ===
const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver(function(entries) {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.style.opacity = '1';
            entry.target.style.transform = 'translateY(0)';
        }
    });
}, observerOptions);

// Observe elements with slide-up animation
document.querySelectorAll('.about-card, .info-card').forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(20px)';
    el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
    observer.observe(el);
});

// === FORM VALIDATION HELPERS ===
function validateRegisterNumber(regNum) {
    // Format: 21CS001
    const pattern = /^[0-9]{2}[A-Z]{2}[0-9]{3}$/;
    return pattern.test(regNum);
}

// Add real-time validation feedback
const registerInput = document.getElementById('registerNumber');
if (registerInput) {
    registerInput.addEventListener('input', function() {
        const value = this.value.toUpperCase();
        this.value = value;
        
        if (value.length > 0) {
            if (validateRegisterNumber(value)) {
                this.style.borderColor = 'var(--success)';
            } else {
                this.style.borderColor = 'var(--error)';
            }
        } else {
            this.style.borderColor = 'var(--border)';
        }
    });
}

// === LOCAL STORAGE FOR RECENT SEARCHES ===
function saveRecentSearch(registerNumber) {
    let recent = JSON.parse(localStorage.getItem('recentSearches') || '[]');
    if (!recent.includes(registerNumber)) {
        recent.unshift(registerNumber);
        recent = recent.slice(0, 5); // Keep only 5 recent
        localStorage.setItem('recentSearches', JSON.stringify(recent));
    }
}

function getRecentSearches() {
    return JSON.parse(localStorage.getItem('recentSearches') || '[]');
}

// === PERFORMANCE OPTIMIZATIONS ===
// Debounce function for search
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// === ACCESSIBILITY ENHANCEMENTS ===
// Add keyboard navigation for role cards
document.querySelectorAll('.role-card').forEach((card, index) => {
    card.setAttribute('tabindex', '0');
    card.setAttribute('role', 'button');
    card.setAttribute('aria-label', card.querySelector('h3').textContent);
    
    card.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            this.click();
        }
    });
});

// Add focus visible styles
document.addEventListener('keydown', function(e) {
    if (e.key === 'Tab') {
        document.body.classList.add('keyboard-nav');
    }
});

document.addEventListener('mousedown', function() {
    document.body.classList.remove('keyboard-nav');
});

// === CONSOLE WELCOME MESSAGE ===
console.log('%c🎓 Exam Hall Navigation System', 'color: #06b6d4; font-size: 20px; font-weight: bold;');
console.log('%cWelcome! This is a student project demonstrating modern web development.', 'color: #9ca3b8; font-size: 12px;');
console.log('%cKeyboard Shortcuts:', 'color: #6366f1; font-weight: bold; margin-top: 10px;');
console.log('%c  • Ctrl/Cmd + K: Quick search', 'color: #9ca3b8;');
console.log('%c  • ESC: Close modals', 'color: #9ca3b8;');

// === EXPORT FOR DEBUGGING ===
window.ExamNavSystem = {
    studentsDatabase,
    navigateToPage,
    switchBlock,
    highlightRoom,
    currentPage: () => currentPage,
    currentBlock: () => currentBlock
};
