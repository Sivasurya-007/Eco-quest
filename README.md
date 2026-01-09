# 🌱 EcoQuest - Gamified Environmental Education Platform

A responsive web application designed for schools and colleges to teach environmental awareness through interactive quizzes, points, and challenges.

## 🎯 Features

### Core Functionality
- **User Authentication**: Student and Teacher registration/login
- **Learning Modules**: Climate Change, Waste Management, Renewable Energy
- **Interactive Quizzes**: MCQ questions with instant feedback
- **Eco Missions**: Environmental challenges for bonus points
- **Gamification**: Points system and achievement badges
- **Progress Tracking**: Individual learning progress dashboard
- **Certificate Download**: PDF certificates for qualified users
- **Leaderboard**: Top students ranking system
- **Admin Panel**: Teachers can add questions and view student scores

### UI/UX Features
- Clean, modern design with green + white theme
- Fully responsive (mobile, tablet, desktop)
- Card-based layout
- Interactive animations and feedback
- Achievement celebrations with confetti effects

## 🎯 New Features Added

### Eco Missions
- Environmental challenges for students
- Simple "Plastic-Free Day" mission
- 100 points reward for completion
- One-time completion per user

### Certificate System
- PDF certificate generation
- Requires 200+ points to unlock
- Includes user name, points, and date
- Professional certificate design

### Updated Points Logic
- Quiz completion: 100 points (simplified)
- Mission completion: 100 points
- New users start with 200 points
- Certificate threshold: 200 points

## 🛠️ Tech Stack

- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Backend**: Flask (Python)
- **Database**: SQLite
- **Styling**: Custom CSS with modern design patterns

## 📁 Project Structure

```
Eco_Quest/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # Project documentation
├── eco_quest.db          # SQLite database (auto-created)
├── templates/            # HTML templates
│   ├── base.html         # Base template
│   ├── index.html        # Homepage
│   ├── login.html        # Login form
│   ├── register.html     # Registration form
│   ├── dashboard.html    # User dashboard
│   ├── module.html       # Learning module content
│   ├── quiz.html         # Quiz interface
│   ├── leaderboard.html  # Top students ranking
│   └── admin.html        # Teacher admin panel
└── static/               # Static files
    ├── css/
    │   └── style.css     # Main stylesheet
    └── js/
        └── main.js       # JavaScript functionality
```

## 🚀 Quick Start

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Installation & Setup

1. **Navigate to project directory**:
   ```bash
   cd Eco_Quest
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **Open your browser** and go to:
   ```
   http://localhost:5000
   ```

The database will be automatically created on first run with sample data.

## 👥 User Roles & Access

### Students
- Register and login to personal dashboard
- Access learning modules with educational content
- Take quizzes and earn points
- View progress and earned badges
- Check leaderboard rankings

### Teachers
- All student features plus:
- Access admin panel
- Add new quiz questions
- View all student scores and progress
- Monitor learning analytics

## 🎮 Gamification System

### Points System
- **100 points** per quiz completion
- **100 points** per mission completion
- **200 points** default for new users
- **Certificate unlock** at 200+ points

### Achievement Badges
- 🌱 **Eco Starter** (50 points) - Complete first module
- 🌍 **Climate Champion** (100 points) - Master climate change
- ♻️ **Waste Warrior** (150 points) - Excel in waste management
- ⚡ **Energy Expert** (200 points) - Renewable energy specialist
- 🏆 **Eco Master** (300 points) - Complete all modules

## 📚 Learning Modules

### 1. Climate Change 🌡️
- Global warming causes and effects
- Greenhouse gas emissions
- Climate impact on ecosystems
- **Sample Questions**: Main causes, temperature rise, mitigation strategies

### 2. Waste Management ♻️
- 3 Rs: Reduce, Reuse, Recycle
- Proper waste disposal methods
- Environmental impact of waste
- **Sample Questions**: Decomposition times, recycling processes, waste reduction

### 3. Renewable Energy ⚡
- Solar, wind, and hydroelectric power
- Sustainable energy benefits
- Energy efficiency practices
- **Sample Questions**: Energy sources, sustainability metrics, green technology

## 🔧 Customization

### Adding New Modules
1. Insert into `modules` table in database
2. Add corresponding questions in `questions` table
3. Update module icons in templates (optional)

### Modifying Point System
- Edit `points` column in `questions` table
- Adjust badge requirements in `badges` table
- Update point calculations in `app.py`

### Styling Changes
- Modify `static/css/style.css` for visual updates
- Update color scheme by changing CSS variables
- Add new animations in `static/js/main.js`

## 🔒 Security Features

- Password hashing using SHA-256
- Session-based authentication
- SQL injection prevention with parameterized queries
- Role-based access control
- Input validation and sanitization

## 📱 Responsive Design

The platform is fully responsive and works seamlessly on:
- **Desktop**: Full-featured experience
- **Tablet**: Optimized layout with touch-friendly interface
- **Mobile**: Compact design with easy navigation

## 🐛 Troubleshooting

### Common Issues

1. **Database not found**:
   - Ensure `app.py` runs successfully to create database
   - Check file permissions in project directory

2. **Module not found errors**:
   - Verify all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version compatibility

3. **Port already in use**:
   - Change port in `app.py`: `app.run(debug=True, port=5001)`
   - Or kill existing process using the port

4. **Static files not loading**:
   - Ensure `static/` folder structure is correct
   - Check file paths in templates

## 🚀 Future Enhancements

- **Discussion Forums**: Student collaboration space
- **Video Content**: Multimedia learning materials
- **Advanced Analytics**: Detailed progress reports
- **Mobile App**: Native iOS/Android applications
- **Multiplayer Challenges**: Team-based competitions
- **AI Recommendations**: Personalized learning paths

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

For questions or issues:
- Check the troubleshooting section
- Review the code comments
- Create an issue in the repository

---

**Happy Learning! 🌍💚**

*Making environmental education fun, interactive, and accessible for everyone.*