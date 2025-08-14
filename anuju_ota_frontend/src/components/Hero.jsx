import { useState } from 'react'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Plane, Building, MapPin, Star } from 'lucide-react'
import FlightSearch from './FlightSearch'
import HotelSearch from './HotelSearch'

const Hero = () => {
  const [activeTab, setActiveTab] = useState('flights')

  return (
    <div className="relative">
      {/* Background Image with Overlay */}
      <div className="absolute inset-0 bg-gradient-to-r from-purple-900/80 to-blue-900/80"></div>
      <div 
        className="relative bg-cover bg-center bg-no-repeat min-h-[600px] flex items-center"
        style={{
          backgroundImage: `url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 600"><defs><linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" style="stop-color:%236366f1;stop-opacity:1" /><stop offset="100%" style="stop-color:%230ea5e9;stop-opacity:1" /></linearGradient></defs><rect width="1200" height="600" fill="url(%23bg)"/><circle cx="200" cy="150" r="3" fill="white" opacity="0.3"/><circle cx="800" cy="100" r="2" fill="white" opacity="0.4"/><circle cx="1000" cy="200" r="4" fill="white" opacity="0.2"/><circle cx="300" cy="400" r="2" fill="white" opacity="0.5"/><circle cx="600" cy="450" r="3" fill="white" opacity="0.3"/><circle cx="900" cy="350" r="2" fill="white" opacity="0.4"/></svg>')`
        }}
      >
        <div className="container mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="text-center mb-12">
            <h1 className="text-4xl md:text-6xl font-bold text-white mb-4">
              Your Journey Starts Here
            </h1>
            <p className="text-xl md:text-2xl text-white/90 mb-2">
              Discover amazing destinations with Anuju
            </p>
            <p className="text-lg text-white/80 max-w-2xl mx-auto">
              Book flights and hotels at the best prices. Experience seamless travel planning with our comprehensive booking platform.
            </p>
          </div>

          {/* Search Tabs */}
          <div className="max-w-5xl mx-auto">
            <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
              <TabsList className="grid w-full grid-cols-2 mb-6 bg-white/10 backdrop-blur-sm">
                <TabsTrigger 
                  value="flights" 
                  className="flex items-center space-x-2 text-white data-[state=active]:bg-white data-[state=active]:text-purple-600"
                >
                  <Plane className="h-4 w-4" />
                  <span>Flights</span>
                </TabsTrigger>
                <TabsTrigger 
                  value="hotels"
                  className="flex items-center space-x-2 text-white data-[state=active]:bg-white data-[state=active]:text-green-600"
                >
                  <Building className="h-4 w-4" />
                  <span>Hotels</span>
                </TabsTrigger>
              </TabsList>
              
              <TabsContent value="flights">
                <FlightSearch />
              </TabsContent>
              
              <TabsContent value="hotels">
                <HotelSearch />
              </TabsContent>
            </Tabs>
          </div>

          {/* Features */}
          <div className="mt-16 grid grid-cols-1 md:grid-cols-3 gap-8 text-center">
            <div className="text-white">
              <div className="bg-white/10 backdrop-blur-sm rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                <MapPin className="h-8 w-8" />
              </div>
              <h3 className="text-xl font-semibold mb-2">Global Destinations</h3>
              <p className="text-white/80">Explore thousands of destinations worldwide with competitive prices</p>
            </div>
            <div className="text-white">
              <div className="bg-white/10 backdrop-blur-sm rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                <Star className="h-8 w-8" />
              </div>
              <h3 className="text-xl font-semibold mb-2">Best Prices</h3>
              <p className="text-white/80">Get the best deals on flights and hotels with our price guarantee</p>
            </div>
            <div className="text-white">
              <div className="bg-white/10 backdrop-blur-sm rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                <Plane className="h-8 w-8" />
              </div>
              <h3 className="text-xl font-semibold mb-2">Easy Booking</h3>
              <p className="text-white/80">Simple and secure booking process with instant confirmation</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Hero

