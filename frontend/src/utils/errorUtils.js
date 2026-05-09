/**
 * Utility functions for handling error display in React components
 */

/**
 * Safely converts an error object to a string for display
 * @param {any} error - The error object or string
 * @returns {string} - Safe string representation of the error
 */
export const formatError = (error) => {
  if (!error) return '';
  
  // If it's already a string, return it
  if (typeof error === 'string') {
    return error;
  }
  
  // If it's an object, try to extract meaningful error messages
  if (typeof error === 'object') {
    // Handle validation error objects with specific structure
    if (error.msg) {
      return error.msg;
    }
    
    // Handle error objects with detail property
    if (error.detail) {
      return error.detail;
    }
    
    // Handle error objects with message property
    if (error.message) {
      return error.message;
    }
    
    // Handle arrays of errors
    if (Array.isArray(error)) {
      return error.map(err => formatError(err)).join(', ');
    }
    
    // Handle objects with multiple error properties
    if (error.errors) {
      return formatError(error.errors);
    }
    
    // Last resort: stringify the object
    try {
      return JSON.stringify(error);
    } catch (e) {
      return 'An error occurred';
    }
  }
  
  // For any other type, convert to string
  return String(error);
};

/**
 * Safely renders an error in JSX
 * @param {any} error - The error object or string
 * @returns {string} - Safe string for JSX rendering
 */
export const renderError = (error) => {
  return formatError(error);
};
