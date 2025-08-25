import { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  Bot, 
  Send, 
  Sparkles, 
  Monitor, 
  Globe, 
  Gamepad2, 
  Image, 
  FileText, 
  Mail, 
  Search,
  Settings,
  Moon,
  Sun,
  Minimize2,
  Maximize2,
  X,
  Play,
  Pause,
  Volume2,
  Wifi,
  Battery,
  Clock
} from 'lucide-react'
import { Button } from '@/components/ui/button.jsx'
import { Input } from '@/components/ui/input.jsx'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { Avatar, AvatarFallback } from '@/components/ui/avatar.jsx'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs.jsx'
import { ScrollArea } from '@/components/ui/scroll-area.jsx'
import './App.css'

function App() {
  const [isDark, setIsDark] = useState(true)
  const [messages, setMessages] = useState([
    {
      id: 1,
      type: 'ai',
      content: "Hey there! I'm Scyen AI, your witty digital assistant! Ready to make some digital magic happen? ✨",
      timestamp: new Date()
    }
  ])
  const [inputMessage, setInputMessage] = useState('')
  const [isTyping, setIsTyping] = useState(false)
  const [activeTab, setActiveTab] = useState('chat')
  const [currentTime, setCurrentTime] = useState(new Date())
  const messagesEndRef = useRef(null)

  // Update time every second
  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 1000)
    return () => clearInterval(timer)
  }, [])

  // Auto scroll to bottom of messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  // Toggle dark mode
  const toggleDarkMode = () => {
    setIsDark(!isDark)
    document.documentElement.classList.toggle('dark')
  }

  // Send message
  const sendMessage = async () => {
    if (!inputMessage.trim()) return

    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: inputMessage,
      timestamp: new Date()
    }

    setMessages(prev => [...prev, userMessage])
    setInputMessage('')
    setIsTyping(true)

    // Simulate AI response
    setTimeout(() => {
      const aiResponses = [
        "Boom! Nailed it! Another victory for team Scyen! 🎯",
        "And that's how it's done! *mic drop* 🎤",
        "Easy as pie! Well, digital pie anyway! 🥧",
        "Mission accomplished! I'm basically unstoppable! 🏆",
        "Another day, another successful task! I'm on fire! 🔥",
        "Perfection achieved! I should probably get a raise... 💰",
        "Task completed with style! I'm pretty awesome, aren't I? 😎",
        "Done and dusted! Time for my victory dance! 💃"
      ]

      const aiMessage = {
        id: Date.now() + 1,
        type: 'ai',
        content: aiResponses[Math.floor(Math.random() * aiResponses.length)],
        timestamp: new Date()
      }

      setMessages(prev => [...prev, aiMessage])
      setIsTyping(false)
    }, 1500)
  }

  // Handle Enter key
  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  // Desktop applications
  const desktopApps = [
    { name: 'Web Browser', icon: Globe, color: 'bg-blue-500' },
    { name: 'Game Studio', icon: Gamepad2, color: 'bg-purple-500' },
    { name: 'Image Editor', icon: Image, color: 'bg-green-500' },
    { name: 'File Manager', icon: FileText, color: 'bg-yellow-500' },
    { name: 'Email Client', icon: Mail, color: 'bg-red-500' },
    { name: 'Research Hub', icon: Search, color: 'bg-indigo-500' }
  ]

  // System stats
  const systemStats = [
    { label: 'CPU', value: '45%', color: 'bg-green-500' },
    { label: 'Memory', value: '62%', color: 'bg-blue-500' },
    { label: 'Storage', value: '78%', color: 'bg-yellow-500' },
    { label: 'Network', value: '92%', color: 'bg-purple-500' }
  ]

  return (
    <div className={`min-h-screen transition-colors duration-300 ${isDark ? 'dark' : ''}`}>
      {/* Virtual Desktop Environment */}
      <div className="h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 dark:from-slate-950 dark:via-purple-950 dark:to-slate-950 relative overflow-hidden">
        
        {/* Animated Background */}
        <div className="absolute inset-0 overflow-hidden">
          <div className="absolute -inset-10 opacity-50">
            <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-purple-500 rounded-full mix-blend-multiply filter blur-xl opacity-70 animate-blob"></div>
            <div className="absolute top-1/3 right-1/4 w-96 h-96 bg-yellow-500 rounded-full mix-blend-multiply filter blur-xl opacity-70 animate-blob animation-delay-2000"></div>
            <div className="absolute bottom-1/4 left-1/3 w-96 h-96 bg-pink-500 rounded-full mix-blend-multiply filter blur-xl opacity-70 animate-blob animation-delay-4000"></div>
          </div>
        </div>

        {/* Desktop Content */}
        <div className="relative z-10 h-full flex flex-col">
          
          {/* Top Bar */}
          <div className="bg-black/20 backdrop-blur-md border-b border-white/10 px-4 py-2 flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <motion.div 
                className="flex items-center space-x-2"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.5 }}
              >
                <Bot className="w-6 h-6 text-purple-400" />
                <span className="text-white font-semibold">Scyen AI</span>
                <Badge variant="secondary" className="text-xs">
                  by Arsalan Sir
                </Badge>
              </motion.div>
            </div>
            
            <div className="flex items-center space-x-4 text-white/80">
              <div className="flex items-center space-x-2">
                <Wifi className="w-4 h-4" />
                <Battery className="w-4 h-4" />
                <Volume2 className="w-4 h-4" />
              </div>
              <div className="flex items-center space-x-1">
                <Clock className="w-4 h-4" />
                <span className="text-sm font-mono">
                  {currentTime.toLocaleTimeString()}
                </span>
              </div>
              <Button
                variant="ghost"
                size="sm"
                onClick={toggleDarkMode}
                className="text-white/80 hover:text-white"
              >
                {isDark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
              </Button>
            </div>
          </div>

          {/* Main Desktop Area */}
          <div className="flex-1 p-6">
            <div className="grid grid-cols-12 gap-6 h-full">
              
              {/* Left Sidebar - Desktop Apps */}
              <div className="col-span-2">
                <Card className="bg-black/20 backdrop-blur-md border-white/10 h-full">
                  <CardHeader>
                    <CardTitle className="text-white flex items-center space-x-2">
                      <Monitor className="w-5 h-5" />
                      <span>Applications</span>
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-3">
                    {desktopApps.map((app, index) => (
                      <motion.div
                        key={app.name}
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: index * 0.1 }}
                        className="flex items-center space-x-3 p-3 rounded-lg bg-white/5 hover:bg-white/10 cursor-pointer transition-colors"
                      >
                        <div className={`p-2 rounded-lg ${app.color}`}>
                          <app.icon className="w-4 h-4 text-white" />
                        </div>
                        <span className="text-white/90 text-sm">{app.name}</span>
                      </motion.div>
                    ))}
                  </CardContent>
                </Card>
              </div>

              {/* Main Content Area */}
              <div className="col-span-8">
                <Card className="bg-black/20 backdrop-blur-md border-white/10 h-full">
                  <CardHeader>
                    <div className="flex items-center justify-between">
                      <CardTitle className="text-white flex items-center space-x-2">
                        <Sparkles className="w-5 h-5 text-purple-400" />
                        <span>Scyen AI Interface</span>
                      </CardTitle>
                      <div className="flex space-x-2">
                        <Button variant="ghost" size="sm" className="text-white/60 hover:text-white">
                          <Minimize2 className="w-4 h-4" />
                        </Button>
                        <Button variant="ghost" size="sm" className="text-white/60 hover:text-white">
                          <Maximize2 className="w-4 h-4" />
                        </Button>
                        <Button variant="ghost" size="sm" className="text-white/60 hover:text-white">
                          <X className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>
                  </CardHeader>
                  <CardContent className="h-full">
                    <Tabs value={activeTab} onValueChange={setActiveTab} className="h-full">
                      <TabsList className="grid w-full grid-cols-4 bg-white/10">
                        <TabsTrigger value="chat" className="text-white data-[state=active]:bg-purple-500">
                          Chat
                        </TabsTrigger>
                        <TabsTrigger value="tools" className="text-white data-[state=active]:bg-purple-500">
                          Tools
                        </TabsTrigger>
                        <TabsTrigger value="tasks" className="text-white data-[state=active]:bg-purple-500">
                          Tasks
                        </TabsTrigger>
                        <TabsTrigger value="settings" className="text-white data-[state=active]:bg-purple-500">
                          Settings
                        </TabsTrigger>
                      </TabsList>

                      {/* Chat Tab */}
                      <TabsContent value="chat" className="h-full flex flex-col mt-4">
                        <ScrollArea className="flex-1 pr-4">
                          <div className="space-y-4">
                            <AnimatePresence>
                              {messages.map((message) => (
                                <motion.div
                                  key={message.id}
                                  initial={{ opacity: 0, y: 20 }}
                                  animate={{ opacity: 1, y: 0 }}
                                  exit={{ opacity: 0, y: -20 }}
                                  className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
                                >
                                  <div className={`flex items-start space-x-3 max-w-[80%] ${message.type === 'user' ? 'flex-row-reverse space-x-reverse' : ''}`}>
                                    <Avatar className="w-8 h-8">
                                      <AvatarFallback className={message.type === 'user' ? 'bg-blue-500' : 'bg-purple-500'}>
                                        {message.type === 'user' ? 'U' : 'S'}
                                      </AvatarFallback>
                                    </Avatar>
                                    <div className={`p-3 rounded-lg ${message.type === 'user' ? 'bg-blue-500 text-white' : 'bg-white/10 text-white'}`}>
                                      <p className="text-sm">{message.content}</p>
                                      <p className="text-xs opacity-70 mt-1">
                                        {message.timestamp.toLocaleTimeString()}
                                      </p>
                                    </div>
                                  </div>
                                </motion.div>
                              ))}
                            </AnimatePresence>
                            
                            {isTyping && (
                              <motion.div
                                initial={{ opacity: 0, y: 20 }}
                                animate={{ opacity: 1, y: 0 }}
                                className="flex justify-start"
                              >
                                <div className="flex items-start space-x-3">
                                  <Avatar className="w-8 h-8">
                                    <AvatarFallback className="bg-purple-500">S</AvatarFallback>
                                  </Avatar>
                                  <div className="p-3 rounded-lg bg-white/10 text-white">
                                    <div className="flex space-x-1">
                                      <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce"></div>
                                      <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                                      <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                                    </div>
                                  </div>
                                </div>
                              </motion.div>
                            )}
                            <div ref={messagesEndRef} />
                          </div>
                        </ScrollArea>
                        
                        <div className="flex space-x-2 mt-4">
                          <Input
                            value={inputMessage}
                            onChange={(e) => setInputMessage(e.target.value)}
                            onKeyPress={handleKeyPress}
                            placeholder="Ask Scyen AI anything..."
                            className="flex-1 bg-white/10 border-white/20 text-white placeholder:text-white/50"
                          />
                          <Button onClick={sendMessage} className="bg-purple-500 hover:bg-purple-600">
                            <Send className="w-4 h-4" />
                          </Button>
                        </div>
                      </TabsContent>

                      {/* Tools Tab */}
                      <TabsContent value="tools" className="mt-4">
                        <div className="grid grid-cols-2 gap-4">
                          {[
                            { name: 'Web Automation', icon: Globe, desc: 'Automate browser tasks' },
                            { name: 'Game Development', icon: Gamepad2, desc: 'Create 2D games' },
                            { name: 'Image Processing', icon: Image, desc: 'Edit and enhance images' },
                            { name: 'File Management', icon: FileText, desc: 'Organize your files' },
                            { name: 'Email Automation', icon: Mail, desc: 'Send automated emails' },
                            { name: 'Research Tools', icon: Search, desc: 'Deep web research' }
                          ].map((tool, index) => (
                            <motion.div
                              key={tool.name}
                              initial={{ opacity: 0, scale: 0.9 }}
                              animate={{ opacity: 1, scale: 1 }}
                              transition={{ delay: index * 0.1 }}
                              className="p-4 rounded-lg bg-white/5 hover:bg-white/10 cursor-pointer transition-colors border border-white/10"
                            >
                              <div className="flex items-center space-x-3 mb-2">
                                <tool.icon className="w-6 h-6 text-purple-400" />
                                <h3 className="text-white font-medium">{tool.name}</h3>
                              </div>
                              <p className="text-white/70 text-sm">{tool.desc}</p>
                            </motion.div>
                          ))}
                        </div>
                      </TabsContent>

                      {/* Tasks Tab */}
                      <TabsContent value="tasks" className="mt-4">
                        <div className="space-y-3">
                          {[
                            { task: 'Create Discord bot', status: 'completed', time: '2 min ago' },
                            { task: 'Process images', status: 'running', time: 'In progress' },
                            { task: 'Web scraping', status: 'pending', time: 'Queued' }
                          ].map((task, index) => (
                            <motion.div
                              key={index}
                              initial={{ opacity: 0, x: -20 }}
                              animate={{ opacity: 1, x: 0 }}
                              transition={{ delay: index * 0.1 }}
                              className="flex items-center justify-between p-3 rounded-lg bg-white/5 border border-white/10"
                            >
                              <div>
                                <h4 className="text-white font-medium">{task.task}</h4>
                                <p className="text-white/60 text-sm">{task.time}</p>
                              </div>
                              <Badge 
                                variant={task.status === 'completed' ? 'default' : task.status === 'running' ? 'secondary' : 'outline'}
                                className={
                                  task.status === 'completed' ? 'bg-green-500' :
                                  task.status === 'running' ? 'bg-yellow-500' : 'bg-gray-500'
                                }
                              >
                                {task.status}
                              </Badge>
                            </motion.div>
                          ))}
                        </div>
                      </TabsContent>

                      {/* Settings Tab */}
                      <TabsContent value="settings" className="mt-4">
                        <div className="space-y-4">
                          <div className="p-4 rounded-lg bg-white/5 border border-white/10">
                            <h3 className="text-white font-medium mb-2">Agent Information</h3>
                            <div className="space-y-2 text-sm">
                              <div className="flex justify-between">
                                <span className="text-white/70">Name:</span>
                                <span className="text-white">Scyen AI</span>
                              </div>
                              <div className="flex justify-between">
                                <span className="text-white/70">Creator:</span>
                                <span className="text-white">Arsalan Sir</span>
                              </div>
                              <div className="flex justify-between">
                                <span className="text-white/70">Version:</span>
                                <span className="text-white">1.0.0</span>
                              </div>
                              <div className="flex justify-between">
                                <span className="text-white/70">Status:</span>
                                <Badge className="bg-green-500">Online</Badge>
                              </div>
                            </div>
                          </div>
                        </div>
                      </TabsContent>
                    </Tabs>
                  </CardContent>
                </Card>
              </div>

              {/* Right Sidebar - System Stats */}
              <div className="col-span-2">
                <Card className="bg-black/20 backdrop-blur-md border-white/10 h-full">
                  <CardHeader>
                    <CardTitle className="text-white flex items-center space-x-2">
                      <Settings className="w-5 h-5" />
                      <span>System</span>
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    {systemStats.map((stat, index) => (
                      <motion.div
                        key={stat.label}
                        initial={{ opacity: 0, x: 20 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: index * 0.1 }}
                        className="space-y-2"
                      >
                        <div className="flex justify-between text-sm">
                          <span className="text-white/70">{stat.label}</span>
                          <span className="text-white">{stat.value}</span>
                        </div>
                        <div className="w-full bg-white/10 rounded-full h-2">
                          <motion.div
                            className={`h-2 rounded-full ${stat.color}`}
                            initial={{ width: 0 }}
                            animate={{ width: stat.value }}
                            transition={{ delay: index * 0.2, duration: 1 }}
                          />
                        </div>
                      </motion.div>
                    ))}
                    
                    <div className="pt-4 border-t border-white/10">
                      <h4 className="text-white font-medium mb-3">Quick Actions</h4>
                      <div className="space-y-2">
                        <Button variant="outline" size="sm" className="w-full text-white border-white/20 hover:bg-white/10">
                          <Play className="w-4 h-4 mr-2" />
                          Run Task
                        </Button>
                        <Button variant="outline" size="sm" className="w-full text-white border-white/20 hover:bg-white/10">
                          <Pause className="w-4 h-4 mr-2" />
                          Pause All
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>
            </div>
          </div>

          {/* Taskbar */}
          <div className="bg-black/30 backdrop-blur-md border-t border-white/10 px-4 py-2">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <motion.div 
                  className="flex items-center space-x-2 px-3 py-1 rounded-lg bg-purple-500/20 border border-purple-500/30"
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                >
                  <Bot className="w-5 h-5 text-purple-400" />
                  <span className="text-white text-sm font-medium">Scyen AI</span>
                </motion.div>
                
                <div className="flex space-x-2">
                  {desktopApps.slice(0, 4).map((app, index) => (
                    <motion.div
                      key={app.name}
                      className={`p-2 rounded-lg ${app.color} cursor-pointer`}
                      whileHover={{ scale: 1.1 }}
                      whileTap={{ scale: 0.9 }}
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: index * 0.1 }}
                    >
                      <app.icon className="w-4 h-4 text-white" />
                    </motion.div>
                  ))}
                </div>
              </div>
              
              <div className="flex items-center space-x-4 text-white/80 text-sm">
                <span>Ready to assist</span>
                <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default App

