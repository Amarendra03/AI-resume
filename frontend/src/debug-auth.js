// Debug script to check authentication status
console.log('🔍 Debugging Authentication Status...');

// Check localStorage
const token = localStorage.getItem('token');
const user = localStorage.getItem('user');

console.log('📱 LocalStorage Contents:');
console.log('Token:', token ? `${token.substring(0, 20)}...` : 'NOT FOUND');
console.log('User:', user ? JSON.parse(user) : 'NOT FOUND');

// Check if user is logged in
if (token && user) {
  console.log('✅ User appears to be logged in');
  
  // Test API call
  fetch('http://localhost:8000/api/v1/users/dashboard', {
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    }
  })
  .then(response => {
    console.log('📡 Dashboard API Status:', response.status);
    if (response.status === 200) {
      console.log('✅ API call successful');
    } else {
      console.log('❌ API call failed');
    }
    return response.json();
  })
  .then(data => {
    console.log('📊 Dashboard Data:', data);
  })
  .catch(error => {
    console.log('❌ API Error:', error);
  });
} else {
  console.log('❌ User is NOT logged in');
  console.log('💡 Please login first');
}

// Export for use in console
window.debugAuth = () => {
  console.log('Token:', localStorage.getItem('token'));
  console.log('User:', localStorage.getItem('user'));
};
