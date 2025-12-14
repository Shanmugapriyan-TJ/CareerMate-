"""
Project Showcase module for CareerMate.
Helps students build professional project portfolios with AI-generated content.
"""
from typing import Dict, List
from . import storage, llm_client
import logging

logger = logging.getLogger("Projects")

def create_project(project_data: Dict) -> Dict:
    """Create and store a new project"""
    try:
        project_id = storage.save_project(project_data)
        return {
            "success": True,
            "project_id": project_id,
            "message": "Project created successfully"
        }
    except Exception as e:
        logger.error(f"Failed to create project: {e}")
        return {
            "success": False,
            "error": str(e)
        }

def generate_readme(project_data: Dict) -> Dict:
    """Generate professional README content using AI"""
    try:
        # Build prompt for AI
        tech_str = ', '.join(project_data.get('technologies', []))
        features_str = ', '.join(project_data.get('features', []))
        
        prompt = f"""
        Generate a professional README.md for this project:
        
        Title: {project_data.get('title', 'Project')}
        Description: {project_data.get('description', '')}
        Technologies: {tech_str}
        Features: {features_str}
        Demo URL: {project_data.get('demo_url', 'N/A')}
        GitHub URL: {project_data.get('github_url', 'N/A')}
        
        Create a well-structured README with:
        1. Project title and description
        2. Features section
        3. Technologies Used section
        4. Installation instructions (if applicable)
        5. Usage examples
        6. Demo link
        7. Contributing guidelines (brief)
        8. License (MIT)
        
        Format in proper Markdown.
        """
        
        # Try to use AI if available
        client = llm_client.get_groq_client()
        
        if client:
            try:
                response = client.chat.completions.create(
                    messages=[
                        {"role": "system", "content": "You are a professional technical writer who creates excellent README documentation."},
                        {"role": "user", "content": prompt}
                    ],
                    model="llama-3.3-70b-versatile",
                    temperature=0.4,
                    timeout=15.0
                )
                
                readme_content = response.choices[0].message.content
                logger.info("AI-generated README created successfully")
                
                return {
                    "success": True,
                    "readme": readme_content,
                    "generated_by": "AI"
                }
            except Exception as e:
                logger.warning(f"AI generation failed: {e}")
                # Fall through to template
        
        # Fallback template if AI not available
        readme_content = generate_template_readme(project_data)
        logger.info("Template README created")
        
        return {
            "success": True,
            "readme": readme_content,
            "generated_by": "Template"
        }
        
    except Exception as e:
        logger.error(f"README generation failed: {e}")
        return {
            "success": False,
            "error": str(e)
        }

def generate_template_readme(project_data: Dict) -> str:
    """Generate a template-based README - NO F-STRING BACKSLASHES"""
    title = project_data.get('title', 'Project')
    description = project_data.get('description', 'A description of the project.')
    technologies = project_data.get('technologies', [])
    features = project_data.get('features', [])
    demo_url = project_data.get('demo_url', '')
    github_url = project_data.get('github_url', '')
    
    # Build README in parts to avoid f-string backslash issues
    parts = []
    
    # Header
    parts.append("# ")
    parts.append(title)
    parts.append("\n\n")
    parts.append(description)
    parts.append("\n\n")
    
    # Features
    parts.append("## 🚀 Features\n\n")
    if features:
        for feature in features:
            parts.append("- ")
            parts.append(feature)
            parts.append("\n")
    else:
        parts.append("- Feature 1\n- Feature 2\n- Feature 3\n")
    parts.append("\n")
    
    # Technologies
    parts.append("## 🛠️ Technologies Used\n\n")
    if technologies:
        for tech in technologies:
            parts.append("- **")
            parts.append(tech)
            parts.append("**\n")
        parts.append("\n")
        # Badges
        for tech in technologies:
            badge_name = tech.replace(' ', '%20')
            parts.append(f"![{tech}](https://img.shields.io/badge/{badge_name}-informational?style=flat-square)\n")
    else:
        parts.append("- Technology 1\n- Technology 2\n")
    parts.append("\n")
    
    # Installation
    parts.append("## 📦 Installation\n\n```bash\n")
    parts.append("# Clone the repository\n")
    repo = github_url if github_url else 'https://github.com/yourusername/project'
    parts.append("git clone ")
    parts.append(repo)
    parts.append("\n\n# Navigate to project directory\n")
    slug = title.lower().replace(' ', '-')
    parts.append("cd ")
    parts.append(slug)
    parts.append("\n\n# Install dependencies\n")
    parts.append("npm install  # or pip install -r requirements.txt\n```\n\n")
    
    # Usage
    parts.append("## 💻 Usage\n\n```bash\n")
    parts.append("# Run the application\n")
    parts.append("npm start  # or python app.py\n```\n\n")
    
    # Demo
    if demo_url:
        parts.append("## 🌐 Live Demo\n\n")
        parts.append("[View Live Demo](")
        parts.append(demo_url)
        parts.append(")\n\n")
    
    # Screenshots
    parts.append("## 📸 Screenshots\n\n_Add screenshots here_\n\n")
    
    # Contributing
    parts.append("## 🤝 Contributing\n\n")
    parts.append("Contributions, issues, and feature requests are welcome!\n\n")
    
    # License
    parts.append("## 📝 License\n\n")
    parts.append("This project is [MIT](LICENSE) licensed.\n\n")
    
    # Author
    parts.append("## 👤 Author\n\n")
    if github_url:
        parts.append("**GitHub**: [")
        parts.append(github_url)
        parts.append("](")
        parts.append(github_url)
        parts.append(")\n\n")
    else:
        parts.append("Your Name\n\n")
    
    # Footer
    parts.append("---\n\n")
    tech_list = ', '.join(technologies[:3]) if technologies else 'modern technologies'
    parts.append("Made with ❤️ using ")
    parts.append(tech_list)
    parts.append("\n")
    
    return ''.join(parts)

def get_user_projects(user_id: str = "default") -> List[Dict]:
    """Get all projects for a user"""
    return storage.get_all_projects()

def export_portfolio(user_id: str = "default") -> Dict:
    """Export complete portfolio as markdown"""
    projects = get_user_projects(user_id)
    
    if not projects:
        return {
            "success": False,
            "message": "No projects found"
        }
    
    # Build portfolio
    parts = []
    parts.append("# My Project Portfolio\n\n")
    parts.append("A showcase of my technical projects and achievements.\n\n---\n\n")
    
    for idx, project in enumerate(projects, 1):
        parts.append(f"## {idx}. {project.get('title', 'Untitled Project')}\n\n")
        parts.append(f"{project.get('description', '')}\n\n")
        
        if project.get('technologies'):
            parts.append("**Technologies**: " + ", ".join(project['technologies']) + "\n\n")
        
        if project.get('demo_url'):
            url = project['demo_url']
            parts.append(f"**Demo**: [{url}]({url})\n\n")
        
        if project.get('github_url'):
            url = project['github_url']
            parts.append(f"**GitHub**: [{url}]({url})\n\n")
        
        parts.append("---\n\n")
    
    return {
        "success": True,
        "portfolio": ''.join(parts),
        "project_count": len(projects)
    }
