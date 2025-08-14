import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Badge } from '@/components/ui/badge'
import { CreditCard, DollarSign, Globe, Shield, CheckCircle } from 'lucide-react'

const PaymentForm = ({ bookingData, onPaymentComplete }) => {
  const [selectedGateway, setSelectedGateway] = useState('stripe')
  const [paymentData, setPaymentData] = useState({
    email: '',
    name: '',
    phone: '',
    country: '',
    currency: 'USD'
  })
  const [gateways, setGateways] = useState({})
  const [feeComparison, setFeeComparison] = useState({})
  const [isProcessing, setIsProcessing] = useState(false)

  useEffect(() => {
    // Fetch available payment gateways
    fetchPaymentGateways()
    
    // Get fee comparison when amount/currency changes
    if (bookingData?.amount && paymentData.currency) {
      fetchFeeComparison()
    }
  }, [bookingData?.amount, paymentData.currency])

  const fetchPaymentGateways = async () => {
    try {
      const response = await fetch('/api/payments/gateways')
      const data = await response.json()
      setGateways(data.gateways)
    } catch (error) {
      console.error('Error fetching payment gateways:', error)
    }
  }

  const fetchFeeComparison = async () => {
    try {
      const response = await fetch('/api/payments/recommend', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          amount: bookingData.amount,
          currency: paymentData.currency,
          country_code: paymentData.country
        })
      })
      const data = await response.json()
      setFeeComparison(data.fee_comparison)
      setSelectedGateway(data.recommended_gateway)
    } catch (error) {
      console.error('Error fetching fee comparison:', error)
    }
  }

  const handleInputChange = (field, value) => {
    setPaymentData(prev => ({
      ...prev,
      [field]: value
    }))
  }

  const processStripePayment = async () => {
    try {
      // Create payment intent
      const response = await fetch('/api/payments/stripe/create-intent', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          amount: bookingData.amount,
          currency: paymentData.currency,
          booking_id: bookingData.booking_id
        })
      })

      const data = await response.json()
      
      if (response.ok) {
        // In a real implementation, you would use Stripe.js here
        // For demo purposes, we'll simulate a successful payment
        setTimeout(() => {
          onPaymentComplete({
            status: 'success',
            payment_id: data.payment_id,
            gateway: 'stripe',
            amount: bookingData.amount,
            currency: paymentData.currency
          })
        }, 2000)
      } else {
        throw new Error(data.error)
      }
    } catch (error) {
      console.error('Stripe payment error:', error)
      onPaymentComplete({
        status: 'error',
        message: error.message
      })
    }
  }

  const processPayPalPayment = async () => {
    try {
      const response = await fetch('/api/payments/paypal/create', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          amount: bookingData.amount,
          currency: paymentData.currency,
          booking_id: bookingData.booking_id,
          return_url: `${window.location.origin}/payment/paypal/success`,
          cancel_url: `${window.location.origin}/payment/paypal/cancel`
        })
      })

      const data = await response.json()
      
      if (response.ok) {
        // Redirect to PayPal approval URL
        window.location.href = data.approval_url
      } else {
        throw new Error(data.error)
      }
    } catch (error) {
      console.error('PayPal payment error:', error)
      onPaymentComplete({
        status: 'error',
        message: error.message
      })
    }
  }

  const processFlutterwavePayment = async () => {
    try {
      const response = await fetch('/api/payments/flutterwave/create', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          amount: bookingData.amount,
          currency: paymentData.currency,
          booking_id: bookingData.booking_id,
          customer: {
            email: paymentData.email,
            name: paymentData.name,
            phone: paymentData.phone
          },
          redirect_url: `${window.location.origin}/payment/flutterwave/callback`
        })
      })

      const data = await response.json()
      
      if (response.ok) {
        // Redirect to Flutterwave payment page
        window.location.href = data.payment_link
      } else {
        throw new Error(data.error)
      }
    } catch (error) {
      console.error('Flutterwave payment error:', error)
      onPaymentComplete({
        status: 'error',
        message: error.message
      })
    }
  }

  const handlePayment = async () => {
    setIsProcessing(true)
    
    try {
      switch (selectedGateway) {
        case 'stripe':
          await processStripePayment()
          break
        case 'paypal':
          await processPayPalPayment()
          break
        case 'flutterwave':
          await processFlutterwavePayment()
          break
        default:
          throw new Error('Invalid payment gateway selected')
      }
    } catch (error) {
      console.error('Payment processing error:', error)
      onPaymentComplete({
        status: 'error',
        message: error.message
      })
    } finally {
      setIsProcessing(false)
    }
  }

  const formatCurrency = (amount, currency) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency
    }).format(amount)
  }

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      {/* Booking Summary */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <DollarSign className="h-5 w-5" />
            <span>Payment Summary</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span>Booking Total:</span>
              <span className="font-semibold">
                {formatCurrency(bookingData?.amount || 0, paymentData.currency)}
              </span>
            </div>
            {feeComparison[selectedGateway] && (
              <>
                <div className="flex justify-between text-sm text-gray-600">
                  <span>Processing Fee:</span>
                  <span>
                    {formatCurrency(feeComparison[selectedGateway].fee, paymentData.currency)}
                  </span>
                </div>
                <div className="flex justify-between font-semibold border-t pt-2">
                  <span>Total to Pay:</span>
                  <span>
                    {formatCurrency(bookingData?.amount || 0, paymentData.currency)}
                  </span>
                </div>
              </>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Customer Information */}
      <Card>
        <CardHeader>
          <CardTitle>Customer Information</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="email">Email Address</Label>
              <Input
                id="email"
                type="email"
                placeholder="your@email.com"
                value={paymentData.email}
                onChange={(e) => handleInputChange('email', e.target.value)}
                required
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="name">Full Name</Label>
              <Input
                id="name"
                placeholder="John Doe"
                value={paymentData.name}
                onChange={(e) => handleInputChange('name', e.target.value)}
                required
              />
            </div>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="phone">Phone Number</Label>
              <Input
                id="phone"
                placeholder="+1 234 567 8900"
                value={paymentData.phone}
                onChange={(e) => handleInputChange('phone', e.target.value)}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="currency">Currency</Label>
              <Select value={paymentData.currency} onValueChange={(value) => handleInputChange('currency', value)}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="USD">USD - US Dollar</SelectItem>
                  <SelectItem value="EUR">EUR - Euro</SelectItem>
                  <SelectItem value="GBP">GBP - British Pound</SelectItem>
                  <SelectItem value="NGN">NGN - Nigerian Naira</SelectItem>
                  <SelectItem value="KES">KES - Kenyan Shilling</SelectItem>
                  <SelectItem value="ZAR">ZAR - South African Rand</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Payment Method Selection */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <CreditCard className="h-5 w-5" />
            <span>Payment Method</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <Tabs value={selectedGateway} onValueChange={setSelectedGateway}>
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="stripe" className="flex items-center space-x-2">
                <span>Stripe</span>
                {selectedGateway === 'stripe' && <Badge variant="secondary">Recommended</Badge>}
              </TabsTrigger>
              <TabsTrigger value="paypal" className="flex items-center space-x-2">
                <span>PayPal</span>
              </TabsTrigger>
              <TabsTrigger value="flutterwave" className="flex items-center space-x-2">
                <span>Flutterwave</span>
              </TabsTrigger>
            </TabsList>

            <TabsContent value="stripe" className="space-y-4">
              <div className="flex items-center space-x-2 text-sm text-gray-600">
                <Shield className="h-4 w-4" />
                <span>Secure international card payments</span>
              </div>
              <div className="text-sm">
                Pay securely with your credit or debit card. Supports Visa, Mastercard, American Express, and more.
              </div>
            </TabsContent>

            <TabsContent value="paypal" className="space-y-4">
              <div className="flex items-center space-x-2 text-sm text-gray-600">
                <Globe className="h-4 w-4" />
                <span>PayPal worldwide payments</span>
              </div>
              <div className="text-sm">
                Pay with your PayPal account or credit card through PayPal's secure platform.
              </div>
            </TabsContent>

            <TabsContent value="flutterwave" className="space-y-4">
              <div className="flex items-center space-x-2 text-sm text-gray-600">
                <Globe className="h-4 w-4" />
                <span>African payment solutions</span>
              </div>
              <div className="text-sm">
                Optimized for African markets. Supports mobile money, bank transfers, and local payment methods.
              </div>
            </TabsContent>
          </Tabs>

          {/* Fee Comparison */}
          {Object.keys(feeComparison).length > 0 && (
            <div className="mt-6 p-4 bg-gray-50 rounded-lg">
              <h4 className="font-semibold mb-3">Fee Comparison</h4>
              <div className="space-y-2">
                {Object.entries(feeComparison).map(([gateway, fees]) => (
                  <div key={gateway} className="flex justify-between text-sm">
                    <span className="capitalize">{gateway}:</span>
                    <span>{formatCurrency(fees.fee, fees.currency)} fee</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Payment Button */}
      <Button
        onClick={handlePayment}
        disabled={isProcessing || !paymentData.email || !paymentData.name}
        className="w-full h-12 bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 text-lg font-semibold"
      >
        {isProcessing ? (
          <div className="flex items-center space-x-2">
            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
            <span>Processing...</span>
          </div>
        ) : (
          <div className="flex items-center space-x-2">
            <CheckCircle className="h-5 w-5" />
            <span>Pay {formatCurrency(bookingData?.amount || 0, paymentData.currency)}</span>
          </div>
        )}
      </Button>

      {/* Security Notice */}
      <div className="text-center text-sm text-gray-600">
        <div className="flex items-center justify-center space-x-2">
          <Shield className="h-4 w-4" />
          <span>Your payment information is secure and encrypted</span>
        </div>
      </div>
    </div>
  )
}

export default PaymentForm

