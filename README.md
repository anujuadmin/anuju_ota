# Anuju Online Travel Agency (OTA)

A comprehensive online travel booking platform built with React and Flask, featuring flight and hotel search, booking management, payment processing, and admin dashboard.

## 🌟 Features

### Core Functionality
- **Flight Search & Booking**: Search flights with Amadeus API integration
- **Hotel Search & Booking**: Find and book hotels worldwide
- **Multi-Payment Support**: Stripe, PayPal, and Flutterwave integration
- **SMS Notifications**: Booking confirmations via Twilio and Africa's Talking
- **User Authentication**: Email/password and social login (Google, Facebook)
- **Admin Dashboard**: Complete management system for users, bookings, and payments

### Technical Highlights
- **Modern UI/UX**: Responsive design with Anuju branding
- **Real-time Data**: Live prices and availability from Amadeus API
- **Secure Payments**: Multiple payment gateways with fraud protection
- **International Support**: Multi-currency and multi-language ready
- **Admin Management**: Comprehensive admin panel for business operations

## 🏗️ Architecture

### Frontend (React + Vite)
- **Framework**: React 19.1.0 with Vite 6.3.5
- **UI Library**: shadcn/ui components with Tailwind CSS
- **State Management**: React hooks and context
- **Routing**: React Router DOM
- **Icons**: Lucide React
- **Charts**: Recharts for analytics

### Backend (Flask)
- **Framework**: Flask with SQLAlchemy ORM
- **Database**: SQLite (development) / PostgreSQL (production)
- **Authentication**: JWT tokens with bcrypt password hashing
- **API Integration**: Amadeus Travel API
- **Payment Processing**: Stripe, PayPal, Flutterwave
- **SMS Services**: Twilio, Africa's Talking

## 📁 Project Structure

```
anuju_ota/
├── anuju_ota_backend/          # Flask backend application
│   ├── src/
│   │   ├── main.py            # Application entry point
│   │   ├── models/            # Database models
│   │   ├── routes/            # API endpoints
│   │   ├── services/          # Business logic
│   │   └── database/          # Database files
│   ├── requirements.txt       # Python dependencies
│   └── .env                   # Environment variables
├── anuju_ota_frontend/        # React frontend application
│   ├── src/
│   │   ├── App.jsx           # Main application component
│   │   ├── components/       # React components
│   │   └── assets/           # Static assets
│   ├── package.json          # Node.js dependencies
│   └── vite.config.js        # Vite configuration
└── docs/                     # Documentation files
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- npm or pnpm

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd anuju_ota_backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

5. **Run the application**
   ```bash
   python src/main.py
   ```

   Backend will be available at `http://localhost:5000`

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd anuju_ota_frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start development server**
   ```bash
   npm run dev
   ```

   Frontend will be available at `http://localhost:5173`

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory with the following variables:

```env
# Database
DATABASE_URL=sqlite:///src/database/app.db

# JWT Secret
JWT_SECRET_KEY=your-secret-key-here

# Amadeus API
AMADEUS_CLIENT_ID=your-amadeus-client-id
AMADEUS_CLIENT_SECRET=your-amadeus-client-secret
AMADEUS_ENVIRONMENT=test  # or 'production'

# Payment Gateways
STRIPE_SECRET_KEY=your-stripe-secret-key
STRIPE_PUBLISHABLE_KEY=your-stripe-publishable-key
PAYPAL_CLIENT_ID=your-paypal-client-id
PAYPAL_CLIENT_SECRET=your-paypal-client-secret
FLUTTERWAVE_SECRET_KEY=your-flutterwave-secret-key

# SMS Services
TWILIO_ACCOUNT_SID=your-twilio-account-sid
TWILIO_AUTH_TOKEN=your-twilio-auth-token
TWILIO_PHONE_NUMBER=your-twilio-phone-number
AFRICASTALKING_USERNAME=your-africastalking-username
AFRICASTALKING_API_KEY=your-africastalking-api-key

# OAuth
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
FACEBOOK_APP_ID=your-facebook-app-id
FACEBOOK_APP_SECRET=your-facebook-app-secret
```

## 👨‍💼 Admin Dashboard

### Default Admin Credentials
- **Email**: admin@anuju.com
- **Password**: AdminPass123!

### Admin Features
- **User Management**: View, edit, and manage user accounts
- **Booking Management**: Monitor and manage all bookings
- **Payment Management**: Track payment statuses and transactions
- **Search & Filter**: Advanced search capabilities across all data
- **Real-time Updates**: Live data updates and notifications

### Accessing Admin Dashboard
1. Navigate to `/admin-login`
2. Enter admin credentials
3. Access full admin functionality

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/login` - User/Admin login
- `POST /api/auth/register` - User registration
- `POST /api/auth/logout` - Logout
- `POST /api/auth/reset-password` - Password reset

### Flights
- `GET /api/flights/search` - Search flights
- `GET /api/flights/price` - Get flight prices
- `POST /api/flights/book` - Book flight
- `GET /api/flights/airports` - Get airports
- `GET /api/flights/airlines` - Get airlines

### Hotels
- `GET /api/hotels/search` - Search hotels
- `GET /api/hotels/offers` - Get hotel offers
- `POST /api/hotels/book` - Book hotel
- `GET /api/hotels/ratings` - Get hotel ratings

### Payments
- `POST /api/payments/stripe` - Process Stripe payment
- `POST /api/payments/paypal` - Process PayPal payment
- `POST /api/payments/flutterwave` - Process Flutterwave payment

### Admin
- `GET /api/admin/users` - Get all users
- `PUT /api/admin/users/:id` - Update user
- `DELETE /api/admin/users/:id` - Delete user
- `GET /api/admin/bookings` - Get all bookings
- `GET /api/admin/payments` - Get all payments

## 🎨 UI/UX Design

### Design System
- **Primary Color**: Anuju Purple (#8B5CF6)
- **Secondary Color**: Blue (#3B82F6)
- **Accent Colors**: Green (#10B981), Orange (#F59E0B)
- **Typography**: Inter font family
- **Components**: shadcn/ui component library

### Responsive Design
- **Mobile First**: Optimized for mobile devices
- **Tablet Support**: Enhanced tablet experience
- **Desktop**: Full desktop functionality
- **Touch Support**: Touch-friendly interactions

## 🔒 Security Features

### Authentication & Authorization
- **JWT Tokens**: Secure token-based authentication
- **Password Hashing**: bcrypt for secure password storage
- **Role-based Access**: Admin and user role separation
- **Session Management**: Secure session handling

### Payment Security
- **PCI Compliance**: Secure payment processing
- **Fraud Detection**: Anti-fraud checks
- **Encrypted Data**: All sensitive data encrypted
- **Secure APIs**: HTTPS-only API communication

## 📱 SMS Notifications

### Supported Providers
- **Twilio**: Global SMS delivery
- **Africa's Talking**: African market focus

### Notification Types
- Booking confirmations
- Payment receipts
- Booking updates
- Cancellation notices

## 🌍 Internationalization

### Currency Support
- USD (US Dollar)
- EUR (Euro)
- GBP (British Pound)
- NGN (Nigerian Naira)
- KES (Kenyan Shilling)
- GHS (Ghanaian Cedi)

### Language Support
- English (default)
- Ready for additional languages

## 🚀 Deployment

### Production Deployment

1. **Backend Deployment**
   ```bash
   # Build and deploy Flask application
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 src.main:app
   ```

2. **Frontend Deployment**
   ```bash
   # Build React application
   npm run build
   # Deploy dist/ folder to web server
   ```

### Docker Deployment

```dockerfile
# Backend Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "src.main:app"]
```

```dockerfile
# Frontend Dockerfile
FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "run", "preview"]
```

## 🧪 Testing

### Running Tests
```bash
# Backend tests
cd anuju_ota_backend
python -m pytest

# Frontend tests
cd anuju_ota_frontend
npm test
```

### Test Coverage
- Unit tests for API endpoints
- Integration tests for payment flows
- UI component tests
- End-to-end testing

## 📊 Monitoring & Analytics

### Performance Monitoring
- API response times
- Database query performance
- Frontend load times
- User interaction tracking

### Business Analytics
- Booking conversion rates
- Revenue tracking
- User engagement metrics
- Popular destinations

## 🤝 Contributing

### Development Workflow
1. Fork the repository
2. Create feature branch
3. Make changes
4. Run tests
5. Submit pull request

### Code Standards
- ESLint for JavaScript
- Black for Python
- Prettier for formatting
- Conventional commits

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

### Documentation
- [API Documentation](docs/api.md)
- [User Guide](docs/user-guide.md)
- [Admin Guide](docs/admin-guide.md)

### Contact
- **Email**: support@anuju.com
- **Website**: https://anuju.com
- **Phone**: +1 (555) 123-4567

## 🔄 Version History

### v1.0.0 (Current)
- Initial release
- Core booking functionality
- Admin dashboard
- Payment integration
- SMS notifications

---

**Built with ❤️ by the Anuju Team**

