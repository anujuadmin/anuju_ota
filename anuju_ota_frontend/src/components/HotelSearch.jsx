import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Calendar, MapPin, Users, Building } from 'lucide-react'

const HotelSearch = () => {
  const [searchData, setSearchData] = useState({
    destination: '',
    checkInDate: '',
    checkOutDate: '',
    rooms: 1,
    adults: 2,
    children: 0
  })

  const handleInputChange = (field, value) => {
    setSearchData(prev => ({
      ...prev,
      [field]: value
    }))
  }

  const handleSearch = () => {
    console.log('Searching hotels with:', searchData)
    // TODO: Implement hotel search API call
  }

  return (
    <div className="w-full max-w-4xl mx-auto">
      <Card className="shadow-lg">
        <CardHeader className="bg-gradient-to-r from-green-600 to-teal-600 text-white rounded-t-lg">
          <CardTitle className="flex items-center space-x-2 text-xl">
            <Building className="h-6 w-6" />
            <span>Search Hotels</span>
          </CardTitle>
        </CardHeader>
        <CardContent className="p-6">
          <div className="space-y-6">
            {/* Destination */}
            <div className="space-y-2">
              <Label htmlFor="destination" className="flex items-center space-x-2">
                <MapPin className="h-4 w-4" />
                <span>Destination</span>
              </Label>
              <Input
                id="destination"
                placeholder="Enter city, hotel name, or landmark"
                value={searchData.destination}
                onChange={(e) => handleInputChange('destination', e.target.value)}
                className="h-12"
              />
            </div>

            {/* Check-in and Check-out Dates */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="checkin" className="flex items-center space-x-2">
                  <Calendar className="h-4 w-4" />
                  <span>Check-in</span>
                </Label>
                <Input
                  id="checkin"
                  type="date"
                  value={searchData.checkInDate}
                  onChange={(e) => handleInputChange('checkInDate', e.target.value)}
                  className="h-12"
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="checkout" className="flex items-center space-x-2">
                  <Calendar className="h-4 w-4" />
                  <span>Check-out</span>
                </Label>
                <Input
                  id="checkout"
                  type="date"
                  value={searchData.checkOutDate}
                  onChange={(e) => handleInputChange('checkOutDate', e.target.value)}
                  className="h-12"
                />
              </div>
            </div>

            {/* Rooms and Guests */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="space-y-2">
                <Label htmlFor="rooms">Rooms</Label>
                <Select value={searchData.rooms.toString()} onValueChange={(value) => handleInputChange('rooms', parseInt(value))}>
                  <SelectTrigger className="h-12">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {[1,2,3,4,5,6,7,8].map(num => (
                      <SelectItem key={num} value={num.toString()}>{num} Room{num > 1 ? 's' : ''}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-2">
                <Label htmlFor="adults" className="flex items-center space-x-2">
                  <Users className="h-4 w-4" />
                  <span>Adults</span>
                </Label>
                <Select value={searchData.adults.toString()} onValueChange={(value) => handleInputChange('adults', parseInt(value))}>
                  <SelectTrigger className="h-12">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {[1,2,3,4,5,6,7,8,9,10].map(num => (
                      <SelectItem key={num} value={num.toString()}>{num} Adult{num > 1 ? 's' : ''}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-2">
                <Label htmlFor="children">Children</Label>
                <Select value={searchData.children.toString()} onValueChange={(value) => handleInputChange('children', parseInt(value))}>
                  <SelectTrigger className="h-12">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {[0,1,2,3,4,5,6,7,8].map(num => (
                      <SelectItem key={num} value={num.toString()}>{num} {num === 1 ? 'Child' : 'Children'}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>

            {/* Search Button */}
            <div className="pt-4">
              <Button 
                onClick={handleSearch}
                className="w-full h-12 bg-gradient-to-r from-green-600 to-teal-600 hover:from-green-700 hover:to-teal-700 text-lg font-semibold"
              >
                Search Hotels
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

export default HotelSearch

