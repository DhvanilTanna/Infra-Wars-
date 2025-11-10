# 🏗️ Terraform PvP Arena

A multiplayer web-based PvP game where players compete to debug Terraform infrastructure code. Built with React, Node.js, Socket.IO, and Monaco Editor.

## 🎮 Game Features

### 🧑‍💻 Multiplayer Gameplay
- **Room-based system**: Create or join rooms with unique Room IDs
- **Exactly 2 players**: First player becomes Red Team, second becomes Blue Team
- **Real-time synchronization**: Live code editing with WebSocket communication
- **10-minute timer**: Race against time to fix all bugs

### 🐞 Terraform Debugging Challenge
- **8 realistic bugs**: 4 bugs per team based on real-world GCP misconfigurations
- **Production-style code**: Modular Terraform layout inspired by Google Cloud Foundation
- **Instant validation**: Mock `terraform validate` with real-time error highlighting
- **Educational content**: Learn proper Terraform and GCP best practices

### 🛠️ Technical Features
- **Monaco Editor**: VS Code-like editing experience with Terraform syntax highlighting
- **Real-time chat**: Communicate with your opponent during the game
- **Live game status**: Track progress, bugs fixed, and timer
- **Responsive UI**: Modern design with team-specific color schemes

## 🏗️ Architecture

### Frontend (React + TailwindCSS)
- **React 18** with functional components and hooks
- **Monaco Editor** for code editing with Terraform syntax support
- **Socket.IO Client** for real-time communication
- **TailwindCSS** for responsive, modern UI design

### Backend (Node.js + Express)
- **Express.js** server with RESTful API endpoints
- **Socket.IO** for WebSocket-based real-time features
- **Y.js** integration for collaborative editing (future enhancement)
- **In-memory game state** management

## 🚀 Quick Start

### Prerequisites
- Node.js 16+ and npm
- Modern web browser with WebSocket support

### Installation

1. **Clone and setup the project:**
```bash
cd terraform-pvp
npm run install-all
```

2. **Start the development servers:**
```bash
npm run dev
```

This will start:
- Backend server on `http://localhost:5000`
- Frontend development server on `http://localhost:3000`

3. **Open your browser:**
- Navigate to `http://localhost:3000`
- Create a room or join an existing one
- Share the Room ID with a friend to start playing!

## 🎯 How to Play

### Game Setup
1. **Create Room**: Click "Create Room" to generate a unique Room ID
2. **Share Room ID**: Give the 8-character Room ID to your opponent
3. **Join Room**: Enter the Room ID and your name to join
4. **Team Assignment**: First player = Red Team, Second player = Blue Team

### Gameplay
1. **Debug Terraform Code**: Each team has 2 files with 4 total bugs to fix
2. **Use the Editor**: Monaco Editor with syntax highlighting and error detection
3. **Validate Code**: Click "Validate Code" to check for errors and track progress
4. **Chat**: Communicate with your opponent using the real-time chat
5. **Win Condition**: First team to fix all 4 bugs wins!

### Red Team Challenges
- **VPC Configuration**: Fix missing `auto_create_subnetworks` and dependency issues
- **Firewall Rules**: Resolve conflicting priorities and invalid protocols

### Blue Team Challenges
- **Organization Policies**: Fix constraint syntax and boolean value errors
- **KMS Configuration**: Resolve missing key ring references

## 🐞 Bug Examples

### Red Team - VPC Module Bug
```hcl
# BUG: Missing auto_create_subnetworks = false
resource "google_compute_network" "vpc" {
  name                    = var.network_name
  project                 = var.project_id
  routing_mode           = "REGIONAL"
  # auto_create_subnetworks = false  # <- ADD THIS
}
```

### Blue Team - Organization Policy Bug
```hcl
# BUG: Invalid constraint syntax
resource "google_org_policy_policy" "restrict_public_ip" {
  name   = "compute.vmExternalIpAccess"  # <- Should be "constraints/compute.vmExternalIpAccess"
  parent = "organizations/${var.organization_id}"
  
  spec {
    rules {
      enforce = tru  # <- Should be "true"
    }
  }
}
```

## 🔧 Development

### Project Structure
```
terraform-pvp/
├── server/                 # Node.js backend
│   ├── index.js           # Main server file
│   └── terraform-repo/    # Sample Terraform files with bugs
├── client/                # React frontend
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── App.js        # Main app component
│   │   └── index.css     # TailwindCSS styles
│   └── public/
├── package.json          # Root package.json with scripts
└── README.md
```

### Available Scripts
- `npm run dev` - Start both frontend and backend in development mode
- `npm run server` - Start only the backend server
- `npm run client` - Start only the frontend development server
- `npm run build` - Build the frontend for production

### API Endpoints
- `POST /api/rooms` - Create a new game room
- `GET /api/rooms/:roomId` - Get room information
- `GET /api/health` - Health check endpoint

### Socket.IO Events
- `joinRoom` - Join a game room
- `chatMessage` - Send chat message
- `validateCode` - Validate Terraform code
- `bugFixed` - Report bug fix progress

## 🎨 UI Features

### Team-Specific Design
- **Red Team**: Red color scheme with offensive security theme
- **Blue Team**: Blue color scheme with defensive security theme
- **Responsive Layout**: Works on desktop and tablet devices

### Real-time Updates
- **Live Timer**: Countdown timer with visual warnings
- **Progress Tracking**: Real-time bug fix progress for both teams
- **Chat System**: Instant messaging between players
- **Game Status**: Live updates on player actions and game state

## 🚀 Future Enhancements

- **Y.js Integration**: Real-time collaborative editing
- **Terraform LSP**: Actual Terraform Language Server integration
- **More Bug Types**: Additional Terraform and cloud provider bugs
- **Spectator Mode**: Allow others to watch ongoing games
- **Leaderboards**: Track wins and completion times
- **Custom Scenarios**: User-generated bug scenarios

## 📝 License

MIT License - feel free to use this project for educational purposes!

## 🤝 Contributing

Contributions welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

---

**Happy debugging! 🐛🔧**
