import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "./ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "./ui/tabs";
import { Button } from "./ui/button";
import { Input } from "./ui/input";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "./ui/table";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "./ui/dialog";
import { Label } from "./ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "./ui/select";

const AdminDashboard = () => {
  const [users, setUsers] = useState([]);
  const [bookings, setBookings] = useState([]);
  const [payments, setPayments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedUser, setSelectedUser] = useState(null);
  const [selectedBooking, setSelectedBooking] = useState(null);
  const [selectedPayment, setSelectedPayment] = useState(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    try {
      const token = localStorage.getItem('token');
      const headers = {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      };

      // Fetch users
      const usersResponse = await fetch('/api/admin/users', { headers });
      if (!usersResponse.ok) throw new Error('Failed to fetch users');
      const usersData = await usersResponse.json();
      setUsers(usersData);

      // Fetch bookings
      const bookingsResponse = await fetch('/api/admin/bookings', { headers });
      if (!bookingsResponse.ok) throw new Error('Failed to fetch bookings');
      const bookingsData = await bookingsResponse.json();
      setBookings(bookingsData);

      // Fetch payments
      const paymentsResponse = await fetch('/api/admin/payments', { headers });
      if (!paymentsResponse.ok) throw new Error('Failed to fetch payments');
      const paymentsData = await paymentsResponse.json();
      setPayments(paymentsData);

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleEditUser = async (user) => {
    setSelectedUser(user);
  };

  const handleDeleteUser = async (userId) => {
    if (!window.confirm('Are you sure you want to delete this user?')) return;
    
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`/api/admin/users/${userId}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (!response.ok) throw new Error('Failed to delete user');
      
      setUsers(users.filter(user => user.user_id !== userId));
      alert('User deleted successfully');
    } catch (err) {
      alert('Error deleting user: ' + err.message);
    }
  };

  const handleUpdateUser = async (userData) => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`/api/admin/users/${selectedUser.user_id}`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(userData)
      });

      if (!response.ok) throw new Error('Failed to update user');
      
      const updatedUser = await response.json();
      setUsers(users.map(user => 
        user.user_id === selectedUser.user_id ? updatedUser.user : user
      ));
      setSelectedUser(null);
      alert('User updated successfully');
    } catch (err) {
      alert('Error updating user: ' + err.message);
    }
  };

  const handleViewBooking = (booking) => {
    setSelectedBooking(booking);
  };

  const handleCancelBooking = async (bookingId) => {
    if (!window.confirm('Are you sure you want to cancel this booking?')) return;
    
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`/api/admin/bookings/${bookingId}`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ booking_status: 'cancelled' })
      });

      if (!response.ok) throw new Error('Failed to cancel booking');
      
      const updatedBooking = await response.json();
      setBookings(bookings.map(booking => 
        booking.booking_id === bookingId ? updatedBooking.booking : booking
      ));
      alert('Booking cancelled successfully');
    } catch (err) {
      alert('Error cancelling booking: ' + err.message);
    }
  };

  const handleViewPayment = (payment) => {
    setSelectedPayment(payment);
  };

  const handleRefundPayment = async (paymentId) => {
    const reason = prompt('Enter refund reason:');
    if (!reason) return;
    
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`/api/admin/payments/${paymentId}/refund`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ reason })
      });

      if (!response.ok) throw new Error('Failed to process refund');
      
      fetchData(); // Refresh data
      alert('Refund processed successfully');
    } catch (err) {
      alert('Error processing refund: ' + err.message);
    }
  };

  const filteredUsers = users.filter(user => 
    user.email.toLowerCase().includes(searchTerm.toLowerCase()) ||
    user.first_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    user.last_name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const filteredBookings = bookings.filter(booking => 
    booking.booking_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
    booking.user_id.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const filteredPayments = payments.filter(payment => 
    payment.payment_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
    payment.booking_id.toLowerCase().includes(searchTerm.toLowerCase())
  );

  if (loading) return <div className="text-center py-10">Loading admin data...</div>;
  if (error) return <div className="text-center py-10 text-red-500">Error: {error}</div>;

  return (
    <div className="container mx-auto py-8">
      <h1 className="text-3xl font-bold mb-6">Admin Dashboard</h1>

      <Tabs defaultValue="users" className="w-full">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="users">Users ({users.length})</TabsTrigger>
          <TabsTrigger value="bookings">Bookings ({bookings.length})</TabsTrigger>
          <TabsTrigger value="payments">Payments ({payments.length})</TabsTrigger>
        </TabsList>
        
        <TabsContent value="users">
          <Card>
            <CardHeader>
              <CardTitle>User Management</CardTitle>
            </CardHeader>
            <CardContent>
              <Input 
                placeholder="Search users..." 
                className="mb-4" 
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>ID</TableHead>
                    <TableHead>Email</TableHead>
                    <TableHead>Name</TableHead>
                    <TableHead>Role</TableHead>
                    <TableHead>Verified</TableHead>
                    <TableHead>Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredUsers.map((user) => (
                    <TableRow key={user.user_id}>
                      <TableCell>{user.user_id.substring(0, 8)}...</TableCell>
                      <TableCell>{user.email}</TableCell>
                      <TableCell>{user.first_name} {user.last_name}</TableCell>
                      <TableCell>{user.role}</TableCell>
                      <TableCell>{user.is_verified ? 'Yes' : 'No'}</TableCell>
                      <TableCell>
                        <Dialog>
                          <DialogTrigger asChild>
                            <Button variant="outline" size="sm" className="mr-2" onClick={() => handleEditUser(user)}>
                              Edit
                            </Button>
                          </DialogTrigger>
                          <DialogContent>
                            <DialogHeader>
                              <DialogTitle>Edit User</DialogTitle>
                            </DialogHeader>
                            {selectedUser && <UserEditForm user={selectedUser} onSave={handleUpdateUser} onCancel={() => setSelectedUser(null)} />}
                          </DialogContent>
                        </Dialog>
                        <Button 
                          variant="destructive" 
                          size="sm" 
                          onClick={() => handleDeleteUser(user.user_id)}
                        >
                          Delete
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </TabsContent>
        
        <TabsContent value="bookings">
          <Card>
            <CardHeader>
              <CardTitle>Booking Management</CardTitle>
            </CardHeader>
            <CardContent>
              <Input 
                placeholder="Search bookings..." 
                className="mb-4" 
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>ID</TableHead>
                    <TableHead>User</TableHead>
                    <TableHead>Type</TableHead>
                    <TableHead>Amount</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead>Payment</TableHead>
                    <TableHead>Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredBookings.map((booking) => (
                    <TableRow key={booking.booking_id}>
                      <TableCell>{booking.booking_id.substring(0, 8)}...</TableCell>
                      <TableCell>{booking.user_id.substring(0, 8)}...</TableCell>
                      <TableCell>{booking.booking_type}</TableCell>
                      <TableCell>{booking.total_amount} {booking.currency}</TableCell>
                      <TableCell>{booking.booking_status}</TableCell>
                      <TableCell>{booking.payment_status}</TableCell>
                      <TableCell>
                        <Dialog>
                          <DialogTrigger asChild>
                            <Button variant="outline" size="sm" className="mr-2" onClick={() => handleViewBooking(booking)}>
                              View
                            </Button>
                          </DialogTrigger>
                          <DialogContent>
                            <DialogHeader>
                              <DialogTitle>Booking Details</DialogTitle>
                            </DialogHeader>
                            {selectedBooking && <BookingDetails booking={selectedBooking} />}
                          </DialogContent>
                        </Dialog>
                        <Button 
                          variant="outline" 
                          size="sm" 
                          onClick={() => handleCancelBooking(booking.booking_id)}
                          disabled={booking.booking_status === 'cancelled'}
                        >
                          Cancel
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </TabsContent>
        
        <TabsContent value="payments">
          <Card>
            <CardHeader>
              <CardTitle>Payment Management</CardTitle>
            </CardHeader>
            <CardContent>
              <Input 
                placeholder="Search payments..." 
                className="mb-4" 
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>ID</TableHead>
                    <TableHead>Booking</TableHead>
                    <TableHead>Amount</TableHead>
                    <TableHead>Gateway</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead>Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredPayments.map((payment) => (
                    <TableRow key={payment.payment_id}>
                      <TableCell>{payment.payment_id.substring(0, 8)}...</TableCell>
                      <TableCell>{payment.booking_id.substring(0, 8)}...</TableCell>
                      <TableCell>{payment.amount} {payment.currency}</TableCell>
                      <TableCell>{payment.payment_gateway}</TableCell>
                      <TableCell>{payment.payment_status}</TableCell>
                      <TableCell>
                        <Dialog>
                          <DialogTrigger asChild>
                            <Button variant="outline" size="sm" className="mr-2" onClick={() => handleViewPayment(payment)}>
                              View
                            </Button>
                          </DialogTrigger>
                          <DialogContent>
                            <DialogHeader>
                              <DialogTitle>Payment Details</DialogTitle>
                            </DialogHeader>
                            {selectedPayment && <PaymentDetails payment={selectedPayment} />}
                          </DialogContent>
                        </Dialog>
                        <Button 
                          variant="outline" 
                          size="sm" 
                          onClick={() => handleRefundPayment(payment.payment_id)}
                          disabled={payment.payment_status !== 'completed'}
                        >
                          Refund
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
};

// User Edit Form Component
const UserEditForm = ({ user, onSave, onCancel }) => {
  const [formData, setFormData] = useState({
    first_name: user.first_name,
    last_name: user.last_name,
    email: user.email,
    phone: user.phone || '',
    role: user.role,
    is_verified: user.is_verified
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    onSave(formData);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <Label htmlFor="first_name">First Name</Label>
        <Input
          id="first_name"
          value={formData.first_name}
          onChange={(e) => setFormData({...formData, first_name: e.target.value})}
          required
        />
      </div>
      <div>
        <Label htmlFor="last_name">Last Name</Label>
        <Input
          id="last_name"
          value={formData.last_name}
          onChange={(e) => setFormData({...formData, last_name: e.target.value})}
          required
        />
      </div>
      <div>
        <Label htmlFor="email">Email</Label>
        <Input
          id="email"
          type="email"
          value={formData.email}
          onChange={(e) => setFormData({...formData, email: e.target.value})}
          required
        />
      </div>
      <div>
        <Label htmlFor="phone">Phone</Label>
        <Input
          id="phone"
          value={formData.phone}
          onChange={(e) => setFormData({...formData, phone: e.target.value})}
        />
      </div>
      <div>
        <Label htmlFor="role">Role</Label>
        <Select value={formData.role} onValueChange={(value) => setFormData({...formData, role: value})}>
          <SelectTrigger>
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="user">User</SelectItem>
            <SelectItem value="admin">Admin</SelectItem>
          </SelectContent>
        </Select>
      </div>
      <div className="flex items-center space-x-2">
        <input
          type="checkbox"
          id="is_verified"
          checked={formData.is_verified}
          onChange={(e) => setFormData({...formData, is_verified: e.target.checked})}
        />
        <Label htmlFor="is_verified">Verified</Label>
      </div>
      <div className="flex justify-end space-x-2">
        <Button type="button" variant="outline" onClick={onCancel}>Cancel</Button>
        <Button type="submit">Save</Button>
      </div>
    </form>
  );
};

// Booking Details Component
const BookingDetails = ({ booking }) => (
  <div className="space-y-2">
    <p><strong>Booking ID:</strong> {booking.booking_id}</p>
    <p><strong>User ID:</strong> {booking.user_id}</p>
    <p><strong>Type:</strong> {booking.booking_type}</p>
    <p><strong>Amount:</strong> {booking.total_amount} {booking.currency}</p>
    <p><strong>Status:</strong> {booking.booking_status}</p>
    <p><strong>Payment Status:</strong> {booking.payment_status}</p>
    <p><strong>Created:</strong> {new Date(booking.created_at).toLocaleString()}</p>
    <p><strong>Updated:</strong> {new Date(booking.updated_at).toLocaleString()}</p>
  </div>
);

// Payment Details Component
const PaymentDetails = ({ payment }) => (
  <div className="space-y-2">
    <p><strong>Payment ID:</strong> {payment.payment_id}</p>
    <p><strong>Booking ID:</strong> {payment.booking_id}</p>
    <p><strong>Amount:</strong> {payment.amount} {payment.currency}</p>
    <p><strong>Gateway:</strong> {payment.payment_gateway}</p>
    <p><strong>Status:</strong> {payment.payment_status}</p>
    <p><strong>Transaction ID:</strong> {payment.transaction_id || 'N/A'}</p>
    <p><strong>Created:</strong> {new Date(payment.created_at).toLocaleString()}</p>
  </div>
);

export default AdminDashboard;


