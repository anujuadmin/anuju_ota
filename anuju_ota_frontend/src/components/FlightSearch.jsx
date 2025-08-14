import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Calendar, MapPin, Users, Plane } from 'lucide-react'

const FlightSearch = () => {
  const [tripType, setTripType] = useState('round-trip')
  const [searchData, setSearchData] = useState({
    origin: '',
    destination: '',
    departureDate: '',
    returnDate: '',
    passengers: {
      adults: 1,
      children: 0,
      infants: 0
    },
    travelClass: 'economy'
  })

  const handleInputChange = (field, value) => {
    setSearchData(prev => ({
      ...prev,
      [field]: value
    }))
  }

  const handlePassengerChange = (type, value) => {
    setSearchData(prev => ({
      ...prev,
      passengers: {
        ...prev.passengers,
        [type]: parseInt(value) || 0
      }
    }))
  }

  const handleSearch = () => {
    console.log('Searching flights with:', searchData)
    // TODO: Implement flight search API call
  }

  return (
    <div className="w-full max-w-4xl mx-auto">
      <Card className="shadow-lg">
        <CardHeader className="bg-gradient-to-r from-purple-600 to-blue-600 text-white rounded-t-lg">
          <CardTitle className="flex items-center space-x-2 text-xl">
            <Plane className="h-6 w-6" />
            <span>Search Flights</span>
          </CardTitle>
        </CardHeader>
        <CardContent className="p-6">
          {/* Trip Type Tabs */}
          <Tabs value={tripType} onValueChange={setTripType} className="mb-6">
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="round-trip">Round Trip</TabsTrigger>
              <TabsTrigger value="one-way">One Way</TabsTrigger>
              <TabsTrigger value="multi-city">Multi City</TabsTrigger>
            </TabsList>
          </Tabs>

          {/* Search Form */}
          <div className="space-y-6">
            {/* Origin and Destination */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="origin" className="flex items-center space-x-2">
                  <MapPin className="h-4 w-4" />
                  <span>From</span>
                </Label>
                <Input
                  id="origin"
                  placeholder="Enter departure city or airport"
                  value={searchData.origin}
                  onChange={(e) => handleInputChange('origin', e.target.value)}
                  className="h-12"
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="destination" className="flex items-center space-x-2">
                  <MapPin className="h-4 w-4" />
                  <span>To</span>
                </Label>
                <Input
                  id="destination"
                  placeholder="Enter destination city or airport"
                  value={searchData.destination}
                  onChange={(e) => handleInputChange('destination', e.target.value)}
                  className="h-12"
                />
              </div>
            </div>

            {/* Dates */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="departure" className="flex items-center space-x-2">
                  <Calendar className="h-4 w-4" />
                  <span>Departure</span>
                </Label>
                <Input
                  id="departure"
                  type="date"
                  value={searchData.departureDate}
                  onChange={(e) => handleInputChange('departureDate', e.target.value)}
                  className="h-12"
                />
              </div>
              {tripType === 'round-trip' && (
                <div className="space-y-2">
                  <Label htmlFor="return" className="flex items-center space-x-2">
                    <Calendar className="h-4 w-4" />
                    <span>Return</span>
                  </Label>
                  <Input
                    id="return"
                    type="date"
                    value={searchData.returnDate}
                    onChange={(e) => handleInputChange('returnDate', e.target.value)}
                    className="h-12"
                  />
                </div>
              )}
            </div>

            {/* Passengers and Class */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label className="flex items-center space-x-2">
                  <Users className="h-4 w-4" />
                  <span>Passengers</span>
                </Label>
                <div className="grid grid-cols-3 gap-2">
                  <div>
                    <Label htmlFor="adults" className="text-xs text-gray-600">Adults</Label>
                    <Select value={searchData.passengers.adults.toString()} onValueChange={(value) => handlePassengerChange('adults', value)}>
                      <SelectTrigger className="h-10">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {[1,2,3,4,5,6,7,8,9].map(num => (
                          <SelectItem key={num} value={num.toString()}>{num}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                  <div>
                    <Label htmlFor="children" className="text-xs text-gray-600">Children</Label>
                    <Select value={searchData.passengers.children.toString()} onValueChange={(value) => handlePassengerChange('children', value)}>
                      <SelectTrigger className="h-10">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {[0,1,2,3,4,5,6,7,8].map(num => (
                          <SelectItem key={num} value={num.toString()}>{num}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                  <div>
                    <Label htmlFor="infants" className="text-xs text-gray-600">Infants</Label>
                    <Select value={searchData.passengers.infants.toString()} onValueChange={(value) => handlePassengerChange('infants', value)}>
                      <SelectTrigger className="h-10">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {[0,1,2,3,4].map(num => (
                          <SelectItem key={num} value={num.toString()}>{num}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </div>
              </div>
              <div className="space-y-2">
                <Label htmlFor="class">Travel Class</Label>
                <Select value={searchData.travelClass} onValueChange={(value) => handleInputChange('travelClass', value)}>
                  <SelectTrigger className="h-12">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="economy">Economy</SelectItem>
                    <SelectItem value="premium-economy">Premium Economy</SelectItem>
                    <SelectItem value="business">Business</SelectItem>
                    <SelectItem value="first">First Class</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>

            {/* Search Button */}
            <div className="pt-4">
              <Button 
                onClick={handleSearch}
                className="w-full h-12 bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 text-lg font-semibold"
              >
                Search Flights
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

export default FlightSearch

