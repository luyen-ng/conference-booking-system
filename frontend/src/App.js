import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

const BASE_API = "http://Conference-booking-ALB-1487092095.us-east-1.elb.amazonaws.com";

const API_CONFIG = {
  ROOM: `${BASE_API}`,
  BOOKING: `${BASE_API}`,
  USER: `${BASE_API}`,
};


function App() {
  const [token, setToken] = useState(localStorage.getItem('token'));

  // Auth State
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [isRegister, setIsRegister] = useState(false);

  // App State
  const [view, setView] = useState("booking");
  const [rooms, setRooms] = useState([]);
  const [myBookings, setMyBookings] = useState([]);

  // Booking Logic State
  const [cities, setCities] = useState([]);
  const [selectedCity, setSelectedCity] = useState("");
  const [selectedRoom, setSelectedRoom] = useState(null);
  const [date, setDate] = useState("");
  const [previewData, setPreviewData] = useState(null);

  // --- MODAL STATE ---
  const [modal, setModal] = useState({ 
    isOpen: false, 
    title: "", 
    message: "" 
  });

  const getTodayString = () => new Date().toISOString().split('T')[0];

  // --- HELPER: Modal ---
  const closeModal = () => setModal({ ...modal, isOpen: false });

  const showModal = (title, message) => {
    setModal({ isOpen: true, title, message });
  };

  // --- HELPER: debug error ---
  const parseErrorMessage = (err) => {
    if (!err.response) return "Network Error or Server Down";
    const data = err.response.data;
    
    // Case 1: data.detail is a simple string
    if (data && typeof data.detail === 'string') {
      return data.detail;
    }
    
    // case 2: data.detail is Array/Object
    if (data && data.detail) {
      if (Array.isArray(data.detail)) {
        return data.detail.map(e => `• ${e.msg} (Field: ${e.loc[1] || 'unknown'})`).join('\n');
      }
      return JSON.stringify(data.detail); // Fallback: biến object thành string đọc được
    }

    return "Unknown Error occurred";
  };

  // --- AUTH ---
  const handleAuth = () => {
    const url = isRegister ? `${API_CONFIG.USER}/register` : `${API_CONFIG.USER}/login`;
    const payload = isRegister ? { email, password, full_name: fullName } : { email, password };

    axios.post(url, payload)
      .then(res => {
        if (isRegister) {
          showModal("Success", "Register Success! Please Login."); // sucess message after register
        } else {
          const t = res.data.access_token;
          setToken(t);
          localStorage.setItem('token', t);
          setView("booking");
        }
      })
      .catch(err => {
        showModal("Authentication Failed", parseErrorMessage(err));
      });
  };

  const handleLogout = () => {
    setToken(null);
    localStorage.removeItem('token');
    setRooms([]);
    setMyBookings([]);
    setSelectedCity("");
    setSelectedRoom(null);
    setPreviewData(null);
    setModal({ isOpen: false, title: "", message: "" });
  };

  // --- DATA FETCHING ---
  const fetchMyBookings = () => {
    axios.get(`${API_CONFIG.BOOKING}/my-bookings`, {
      headers: { Authorization: `Bearer ${token}` }
    })
      .then(res => {
              // --- sort bookings data ---
              const sortedData = res.data.sort((a, b) => {
                // compare by date descending
                if (b.date !== a.date) {
                  return b.date.localeCompare(a.date);
                }
                // if dates are the same, compare by room_name ascending
                return a.room_name.localeCompare(b.room_name);
              });
            
              setMyBookings(sortedData);
            })      
      .catch(err => console.error(err));
  };

  useEffect(() => {
    if (token) {
      if (view === "booking") {
        axios.get(`${API_CONFIG.ROOM}/rooms`)
          .then(res => {
            setRooms(res.data);
            const uniqueCities = [...new Set(res.data.map(r => r.city))];
            setCities(uniqueCities);
            if (uniqueCities.length > 0) setSelectedCity(uniqueCities[0]);
          })
          .catch(err => console.error(err));
      } else if (view === "my-bookings") {
        fetchMyBookings();
      }
    }
  }, [token, view]);

  // --- BOOKING ACTION ---
  const handleDateChange = (e) => {
    const newDate = e.target.value;
    setDate(newDate);
    setPreviewData(null);

    if (newDate && selectedRoom) {
      axios.post(`${API_CONFIG.BOOKING}/preview`, {
        room_id: selectedRoom,
        date: newDate
      })
        .then(res => setPreviewData(res.data))
        .catch(err => console.error(err));
    }
  };

  const handleBook = () => {
    if (!selectedRoom || !date) return showModal("Info", "Please select room and date.");

    axios.post(`${API_CONFIG.BOOKING}/book`, {
      room_id: selectedRoom,
      date: date
    }, {
      headers: { Authorization: `Bearer ${token}` }
    })
      .then(res => {
        showModal("Booking Confirmed!", `Total Price: £${res.data.final_price}\nYour booking has been saved.`);
        setView("my-bookings");
        setSelectedRoom(null);
        setDate("");
        setPreviewData(null);
      })
      .catch(err => {
        showModal("Booking Failed", parseErrorMessage(err));
      });
  };

  // --- CANCEL ACTION ---
  const handleCancel = (bookingId, bookingDate) => {
    if (bookingDate < getTodayString()) return showModal("Error", "Cannot cancel past bookings.");
    
    if (!window.confirm("Are you sure you want to cancel this booking?")) return;

    axios.delete(`${API_CONFIG.BOOKING}/bookings/${bookingId}`, {
      headers: { Authorization: `Bearer ${token}` }
    })
      .then(() => {
        setMyBookings(prev => prev.map(b => {
          if (b.id === bookingId) {
            return { ...b, status: 'cancelled' }; 
          }
          return b;
        }));
        showModal("Success", "Booking cancelled successfully.");
      })
      .catch(err => showModal("Cancel Failed", parseErrorMessage(err)));
  };

  // --- COMPONENT: MODAL ---
  const RenderModal = () => {
    if (!modal.isOpen) return null;
    return (
      <div className="modal-overlay" onClick={closeModal}>
        <div className="modal-content" onClick={e => e.stopPropagation()}>
          <div className="modal-header">
            <h3>{modal.title}</h3>
            <span className="close-icon" onClick={closeModal}>&times;</span>
          </div>
          <div className="modal-body">
            {modal.message}
          </div>
          <div className="modal-footer">
            <button className="btn btn-close" onClick={closeModal}>Close</button>
          </div>
        </div>
      </div>
    );
  };

  // --- RENDER MAIN ---
  if (!token) {
    return (
      <div className="container">
        {/* Render Modal for Login/Register */}
        <RenderModal /> 
        
        <div className="auth-container">
          <h2>Login / Register</h2>
          <input className="input-field" placeholder="Email" onChange={e => setEmail(e.target.value)} />
          <input className="input-field" type="password" placeholder="Password" onChange={e => setPassword(e.target.value)} />
          {isRegister && <input className="input-field" placeholder="Full Name" onChange={e => setFullName(e.target.value)} />}
          <button className="btn btn-primary" onClick={handleAuth}>{isRegister ? "Register" : "Login"}</button>
          <p onClick={() => setIsRegister(!isRegister)} style={{ cursor: 'pointer', color: '#007bff', marginTop: 15 }}>
            {isRegister ? "Go to Login" : "Go to Register"}
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="container">
      {/* set Modal */}
      <RenderModal />

      <div className="header">
        <h1 style={{ margin: 0 }}>Conference Hub</h1>
        <div className="nav-buttons">
          <button className={`btn btn-nav ${view === "booking" ? "active" : ""}`} onClick={() => setView("booking")}>
            Book Room
          </button>
          <button className={`btn btn-nav ${view === "my-bookings" ? "active" : ""}`} onClick={() => setView("my-bookings")}>
            My Bookings
          </button>
          <button className="btn btn-logout" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </div>

      {view === "booking" && (
        <div>
          <h3>1. Select City</h3>
          <select
            className="city-select"
            value={selectedCity}
            onChange={e => {
              setSelectedCity(e.target.value);
              setSelectedRoom(null);
              setPreviewData(null);
              setDate("");
            }}
          >
            <option value="" disabled>-- Choose a City --</option>
            {cities.map(c => <option key={c} value={c}>{c}</option>)}
          </select>

          {selectedCity && (
            <div style={{ animation: 'fadeIn 0.5s' }}>
              <h3>2. Available Rooms in {selectedCity}</h3>
              <div className="rooms-grid">
                {rooms.filter(r => r.city === selectedCity).map(r => (
                  <div key={r.id} className={`room-card ${selectedRoom === r.id ? 'selected' : ''}`}>
                    <h4>{r.name}</h4>
                    
                    <p style={{margin:'5px 0', fontSize:'0.9em', color:'#555'}}>
                      {r.location_name}
                    </p>                  
                    <p style={{margin:'5px 0', fontSize:'0.95em'}}>
                      Capacity: <b>{r.capacity ? r.capacity : 'N/A'} ppl</b>
                    </p>

                    <p style={{fontWeight:'bold', color:'#007bff'}}>£{r.base_price} / day</p>
                    
                    <button className="btn btn-primary" onClick={() => {
                        setSelectedRoom(r.id);
                        setDate("");
                        setPreviewData(null);
                    }}>
                      {selectedRoom === r.id ? 'Selected' : 'Select'}
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {selectedRoom && (
            <div className="booking-form">
              <h3>3. Pick a Date</h3>
              <div style={{ display: 'flex', gap: 10, alignItems: 'center', flexWrap: 'wrap' }}>
                <label>Date:</label>
                <input
                  type="date"
                  className="input-field"
                  style={{ maxWidth: 200, margin: 0 }}
                  value={date}
                  onChange={handleDateChange}
                  min={getTodayString()}
                />
              </div>

              {previewData && (
                <div className="preview-box">
                  <p><b>Weather Forecast:</b> {previewData.temp}°C</p>
                  <p><b>Total Price:</b> <span style={{ color: 'red', fontSize: '1.2em' }}>£{previewData.final_price}</span></p>
                  <p style={{ fontSize: '0.85em', color: '#555' }}>
                    (Base: £{previewData.base_price} + Surcharge: {previewData.surcharge_percent.toFixed(0)}%)
                  </p>
                  <button className="btn btn-primary" style={{ background: 'green', marginTop: 10 }} onClick={handleBook}>
                    Confirm Booking
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {view === "my-bookings" && (
        <div style={{ animation: 'fadeIn 0.5s' }}>
          <h3>My Bookings</h3>
          {myBookings.length === 0 ? <p>No bookings found.</p> : (
            <table className="styled-table">
              <thead>
                <tr>
                  <th>Room</th>
                  <th>Date</th>
                  <th>Temp</th>
                  <th>Price (£)</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {myBookings.map((b, idx) => {
                  const isFuture = b.date >= getTodayString();
                  const canCancel = isFuture && b.status !== 'cancelled';
                  return (
                    <tr key={b.id || idx}>
                      <td><b>{b.room_name}</b></td>
                      <td>{b.date}</td>
                      <td>{b.temp}°C</td>
                      <td>£{b.final_price}</td>
                      <td>
                        <span style={{
                          padding: '5px 10px', borderRadius: '15px', fontSize: '0.8em',
                          background: b.status === 'confirmed' ? '#d4edda' : '#f8d7da',
                          color: b.status === 'confirmed' ? '#155724' : '#721c24'
                        }}>
                          {b.status}
                        </span>
                      </td>
                      <td>
                        {canCancel ? (
                          <button className="btn btn-cancel" onClick={() => handleCancel(b.id, b.date)}>Cancel</button>
                        ) : (
                          <span style={{ color: '#999', fontSize: '0.8em' }}>
                            {b.status === 'cancelled' ? 'Cancelled' : 'Done'}
                          </span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  );
}

export default App;