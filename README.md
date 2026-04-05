# South African Voting System

A comprehensive electronic voting system designed for South African elections, supporting national, regional, and provincial voting across all 9 provinces.

## Features

### Multi-Level Voting System
- **National Elections**: Vote for national political parties
- **Regional Elections**: Vote for regional candidates (North, South, East, West regions)
- **Provincial Elections**: Vote for provincial candidates in all 9 South African provinces:
  - Gauteng
  - Western Cape
  - Eastern Cape
  - KwaZulu-Natal
  - Free State
  - Limpopo
  - Mpumalanga
  - North West
  - Northern Cape

### Voter Management
- Secure voter registration and authentication
- Citizenship verification
- Vote tracking to prevent double voting
- Province-based voter assignment

### User Interface
- Modern GUI built with CustomTkinter
- Visual candidate selection with party logos and photos
- Real-time vote confirmation
- Celebration effects upon successful voting

### Database Management
- SQLite database for data persistence
- Automated database migration scripts
- Vote reset functionality for testing
- Backup system for data safety

## Project Structure

```
├── Voting_gui.py          # Main GUI application
├── System.py              # Backend database and voter management
├── migrate_db.py          # Database migration script
├── reset_db.py            # Vote reset and backup script
├── voting_system.db       # SQLite database file
├── assets/
│   └── candidates/        # Candidate images (logos and photos)
└── README.md             # This file
```

## Requirements

- Python 3.x
- Required packages:
  - customtkinter
  - pillow (PIL)
  - sqlite3 (built-in with Python)

## Installation

1. Clone or download the project files
2. Install required dependencies:
   ```bash
   pip install customtkinter pillow
   ```
3. Run the database migration to ensure proper setup:
   ```bash
   python migrate_db.py
   ```

## Usage

### Running the Application
```bash
python Voting_gui.py
```

### Database Management
- **Migrate Database**: `python migrate_db.py`
- **Reset Votes**: `python reset_db.py` (creates backup automatically)

### Sample Voters
The system includes 9 sample voters (one per province) for testing:
- ID_GAUTENG (Gauteng)
- ID_WC (Western Cape)
- ID_EC (Eastern Cape)
- ID_KZN (KwaZulu-Natal)
- ID_FS (Free State)
- ID_LIM (Limpopo)
- ID_MP (Mpumalanga)
- ID_NW (North West)
- ID_NC (Northern Cape)

## Database Schema

### Tables
- `voters`: Voter information and voting status
- `national_votes`: National election results
- `regional_votes`: Regional election results
- `provincial_votes`: Provincial election results

### Key Features
- Voter authentication by ID
- Prevention of multiple voting
- Real-time vote tallying
- Province-specific candidate listings

## Security Features

- Voter ID verification
- Vote status tracking
- Database integrity checks
- Automatic backups before resets

## Development Notes

- Built for South African electoral system
- Supports all major political parties
- Modular design for easy expansion
- Comprehensive candidate image assets

## License

This project is for educational and demonstration purposes. Ensure compliance with local electoral laws and regulations before any real-world deployment.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Disclaimer

This is a simulation system for educational purposes. It is not intended for actual election use without proper security audits and compliance with electoral authorities.</content>
<parameter name="filePath">c:\Users\siphe\Voting System\README.md