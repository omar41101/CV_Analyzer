import re
import json
import os
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

try:
    import PyPDF2
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

class AdvancedResumeAnalyzer:
    def __init__(self):
        self.setup_keywords()
        self.setup_advanced_metrics()
        self.setup_contact_patterns()
        
    def setup_keywords(self):
        """Mots-clés étendus pour analyse précise"""
        self.required_sections = {
            'fr': ['expérience', 'éducation', 'compétences', 'projets', 'formation', 'langues'],
            'en': ['experience', 'education', 'skills', 'projects', 'training', 'languages']
        }
        
        self.tech_keywords = {
            'backend': {
                'fr': ['node.js', 'express', 'api', 'rest', 'graphql', 'microservices', 'mongodb', 
                       'mysql', 'postgresql', 'redis', 'docker', 'kubernetes', 'aws', 'azure', 
                       'server', 'backend', 'architecture', 'sql', 'nosql', 'authentication'],
                'en': ['node.js', 'express', 'api', 'rest', 'graphql', 'microservices', 'mongodb',
                       'mysql', 'postgresql', 'redis', 'docker', 'kubernetes', 'aws', 'azure',
                       'server', 'backend', 'architecture', 'sql', 'nosql', 'authentication'],
                'weights': {
                    'node.js': 2, 'express': 2, 'api': 2, 'microservices': 2,
                    'docker': 1.5, 'kubernetes': 1.5, 'aws': 1.5, 'mongodb': 1.5
                }
            },
            'frontend': {
                'fr': ['react', 'angular', 'vue', 'javascript', 'typescript', 'html', 'css', 
                       'sass', 'redux', 'webpack', 'responsive', 'ux', 'ui', 'frontend'],
                'en': ['react', 'angular', 'vue', 'javascript', 'typescript', 'html', 'css',
                       'sass', 'redux', 'webpack', 'responsive', 'ux', 'ui', 'frontend'],
                'weights': {
                    'react': 2, 'angular': 2, 'vue': 2, 'typescript': 1.5,
                    'redux': 1.5, 'webpack': 1.5
                }
            },
            'blockchain': {
                'fr': ['solidity', 'web3', 'ethereum', 'smart contract', 'nft', 'blockchain', 
                       'crypto', 'defi', 'token', 'metamask', 'hardhat', 'truffle'],
                'en': ['solidity', 'web3', 'ethereum', 'smart contract', 'nft', 'blockchain',
                       'crypto', 'defi', 'token', 'metamask', 'hardhat', 'truffle'],
                'weights': {
                    'solidity': 2, 'web3': 2, 'ethereum': 2, 'smart contract': 2,
                    'defi': 1.5, 'nft': 1.5
                }
            },
            'devops': {
                'fr': ['docker', 'kubernetes', 'aws', 'azure', 'ci/cd', 'jenkins', 'git', 
                       'déploiement', 'infrastructure', 'monitoring', 'terraform', 'ansible'],
                'en': ['docker', 'kubernetes', 'aws', 'azure', 'ci/cd', 'jenkins', 'git',
                       'deployment', 'infrastructure', 'monitoring', 'terraform', 'ansible'],
                'weights': {
                    'docker': 2, 'kubernetes': 2, 'aws': 2, 'ci/cd': 2,
                    'terraform': 1.5, 'jenkins': 1.5
                }
            },
            'marketing': {
                'fr': ['marketing', 'campagne', 'publicité', 'seo', 'sem', 'branding', 
                       'réseaux sociaux', 'analyse de marché', 'content marketing', 'email marketing', 
                       'google analytics', 'stratégie digitale', 'social media', 'market analysis'],
                'en': ['marketing', 'campaign', 'advertising', 'seo', 'sem', 'branding', 
                       'social media', 'market analysis', 'content marketing', 'email marketing', 
                       'google analytics', 'digital strategy', 'digital marketing', 'product marketing'],
                'weights': {
                    'seo': 2, 'sem': 2, 'branding': 2, 'content marketing': 2, 'digital marketing': 2,
                    'google analytics': 1.5, 'social media': 1.5, 'email marketing': 1.5
                }
            },
            'data_science': {
                'fr': ['python', 'r', 'machine learning', 'deep learning', 'data analysis', 
                       'statistiques', 'pandas', 'numpy', 'tensorflow', 'sklearn', 'visualisation', 
                       'big data', 'sql', 'data visualization', 'predictive modeling'],
                'en': ['python', 'r', 'machine learning', 'deep learning', 'data analysis', 
                       'statistics', 'pandas', 'numpy', 'tensorflow', 'sklearn', 'visualization', 
                       'big data', 'sql', 'data visualization', 'predictive modeling'],
                'weights': {
                    'python': 2, 'machine learning': 2, 'deep learning': 2, 'pandas': 1.5,
                    'tensorflow': 1.5, 'sql': 1.5, 'data analysis': 1.5, 'statistics': 1.5
                }
            },
            'project_management': {
                'fr': ['gestion de projet', 'agile', 'scrum', 'kanban', 'pmp', 'prince2', 
                       'planification', 'budget', 'leadership', 'coordination', 'jira', 'trello',
                       'project planning', 'risk management', 'stakeholder management'],
                'en': ['project management', 'agile', 'scrum', 'kanban', 'pmp', 'prince2', 
                       'planning', 'budget', 'leadership', 'coordination', 'jira', 'trello',
                       'project planning', 'risk management', 'stakeholder management'],
                'weights': {
                    'agile': 2, 'scrum': 2, 'project management': 2, 'leadership': 1.5,
                    'jira': 1.5, 'pmp': 1.5, 'risk management': 1.5, 'stakeholder management': 1.5
                }
            }
        }
        
        self.soft_skills = {
            'fr': ['leadership', 'communication', 'travail d\'équipe', 'résolution de problèmes',
                   'créativité', 'adaptabilité', 'gestion du temps', 'agile', 'scrum'],
            'en': ['leadership', 'communication', 'teamwork', 'problem solving',
                   'creativity', 'adaptability', 'time management', 'agile', 'scrum']
        }

        self.role_specific_tips = {
            'backend': {
                'node.js': 'Mention Node.js projects with specific frameworks like Express.',
                'docker': 'Highlight containerization experience using Docker.',
                'api': 'Include experience in designing or implementing REST or GraphQL APIs.',
                'microservices': 'Describe work with microservices architecture.'
            },
            'frontend': {
                'react': 'Include React projects with state management tools like Redux.',
                'typescript': 'Showcase TypeScript usage in frontend applications.',
                'javascript': 'Highlight advanced JavaScript skills in UI development.',
                'css': 'Mention use of CSS frameworks or responsive design techniques.'
            },
            'blockchain': {
                'solidity': 'Detail experience with Solidity for smart contract development.',
                'web3': 'Include projects integrating Web3 technologies.',
                'ethereum': 'Mention work with Ethereum-based applications or DApps.',
                'nft': 'Highlight experience with NFT creation or marketplaces.'
            },
            'devops': {
                'docker': 'Describe containerization and orchestration with Docker.',
                'kubernetes': 'Include experience with Kubernetes for deployment.',
                'aws': 'Highlight cloud infrastructure management with AWS.',
                'ci/cd': 'Mention setting up CI/CD pipelines with tools like Jenkins.'
            },
            'marketing': {
                'seo': 'Include SEO strategies and tools like Google Analytics.',
                'branding': 'Highlight branding campaigns with measurable outcomes.',
                'content marketing': 'Describe content marketing strategies and results.',
                'social media': 'Mention managing social media campaigns or analytics.'
            },
            'data_science': {
                'python': 'Mention Python libraries like Pandas or TensorFlow used in data analysis.',
                'machine learning': 'Describe machine learning projects with specific algorithms.',
                'sql': 'Highlight SQL usage in data querying and analysis.',
                'data visualization': 'Include experience with visualization tools like Tableau.'
            },
            'project_management': {
                'agile': 'Detail experience with Agile methodologies in project delivery.',
                'scrum': 'Mention leading Scrum teams or sprint planning.',
                'jira': 'Include use of Jira for project tracking and team coordination.',
                'leadership': 'Highlight leadership in managing cross-functional teams.'
            }
        }

    def setup_contact_patterns(self):
        """Define contact patterns for ATS compatibility checks"""
        self.contact_patterns = {
            'fr': [r'\b[\w\.-]+@[\w\.-]+\.\w+\b', r'\b\d{10}\b', r'\b\d{2}\s*\d{2}\s*\d{2}\s*\d{2}\s*\d{2}\b'],
            'en': [r'\b[\w\.-]+@[\w\.-]+\.\w+\b', r'\b\d{10}\b', r'\b\d{3}-\d{3}-\d{4}\b']
        }

    def setup_advanced_metrics(self):
        """Métriques d'analyse avancées"""
        self.quantified_patterns = {
            'fr': [
                r'(\d+)%?\s*(augmentation|augmenté|réduction|réduit|amélioration|augmentation|amélioré|augmenter)',
                r'(\d+)\s*(ans?|mois)\s*d\'?expérience',
                r'(\d+)\s*(projets?|applications?|systèmes)',
                r'(\d+)\s*(équipe|personnes|membres|utilisateurs|clients)',
                r'(\d+)\s*fois|\b(\d+)x\b',
                r'gpa\s*[:\-]?\s*([0-9]+\.?[0-9]*)',
                r'(\d+)\s*%'
            ],
            'en': [
                r'(\d+)%?\s*(increase|decrease|improvement|reduction|growth|improved)',
                r'(\d+)\s*(years?|months?)\s*experience',
                r'(\d+)\s*(projects?|applications?|systems)',
                r'(\d+)\s*(team|people|members|users|clients)',
                r'(\d+)\s*times|\b(\d+)x\b',
                r'gpa\s*[:\-]?\s*([0-9]+\.?[0-9]*)',
                r'(\d+)\s*%'
            ]
        }

    def detect_language(self, text):
        """Détection avancée de la langue"""
        text_lower = text.lower()
        
        french_indicators = ['expérience', 'compétences', 'projets', 'éducation', 'stage', 
                           'entreprise', 'curriculum vitae', 'cv', 'mission', 'tâches']
        english_indicators = ['experience', 'skills', 'projects', 'education', 'internship', 
                            'company', 'resume', 'objective', 'mission', 'tasks']
        
        fr_count = sum(1 for word in french_indicators if word in text_lower)
        en_count = sum(1 for word in english_indicators if word in text_lower)
        
        return 'fr' if fr_count > en_count else 'en'

    def calculate_ats_score(self, text, language, keyword_analysis, section_completeness):
        """Calculate ATS compatibility score"""
        ats_score = 0
        
        # Keyword density (40% of ATS score)
        target_coverage = keyword_analysis['target_role_coverage']
        keyword_density = target_coverage['percentage']
        ats_score += (keyword_density / 100) * 40
        
        # Section completeness (30% of ATS score)
        section_count = sum(section_completeness.values())
        section_percentage = (section_count / len(section_completeness)) * 100
        ats_score += (section_percentage / 100) * 30
        
        # Formatting and machine-readability (20% of ATS score)
        formatting_score = 0
        if not re.search(r'[\x00-\x08\x0B\x0C\x0E-\x1F]', text):  # No non-printable characters
            formatting_score += 10
        if len(text.splitlines()) > 5:  # Reasonable line count
            formatting_score += 5
        if not re.search(r'\b(image|picture|graphic)\b', text.lower()):  # No image references
            formatting_score += 5
        ats_score += (formatting_score / 20) * 20
        
        # Contact information presence (10% of ATS score)
        contact_score = 0
        for pattern in self.contact_patterns[language]:
            if re.search(pattern, text):
                contact_score += 3.33
        ats_score += (contact_score / 10) * 10
        
        return round(min(ats_score, 100), 1)

    def analyze_resume(self, resume_text, target_role='backend'):
        """Analyse complète avancée"""
        if not resume_text or not resume_text.strip():
            return {'success': False, 'error': 'Texte du CV vide ou invalide'}
        
        language = self.detect_language(resume_text)
        
        analysis = {
            'success': True,
            'score': 0,
            'ats_score': 0,
            'language': language,
            'target_role': target_role,
            'section_completeness': {},
            'keyword_analysis': {},
            'quantified_results': [],
            'soft_skills_found': [],
            'readability_metrics': {},
            'experience_analysis': {},
            'detailed_scores': {},
            'recommendations': []
        }
        
        # Analyses
        analysis['section_completeness'] = self._check_sections(resume_text, language)
        analysis['keyword_analysis'] = self._analyze_keywords(resume_text, target_role, language)
        analysis['quantified_results'] = self._find_quantified_results(resume_text, language)
        analysis['soft_skills_found'] = self._analyze_soft_skills(resume_text, language)
        analysis['readability_metrics'] = self._analyze_readability(resume_text, language)
        analysis['experience_analysis'] = self._analyze_experience(resume_text, language)
        
        # Calculate scores
        analysis['detailed_scores'] = self._calculate_detailed_scores(analysis, target_role)
        analysis['score'] = analysis['detailed_scores']['overall']
        analysis['ats_score'] = self.calculate_ats_score(resume_text, language, analysis['keyword_analysis'], analysis['section_completeness'])
        
        # Recommendations
        analysis['recommendations'] = self._generate_advanced_recommendations(resume_text, analysis, target_role, language)
        
        return analysis

    def _check_sections(self, text, language):
        sections_found = {}
        text_lower = text.lower()
        
        for section in self.required_sections[language]:
            sections_found[section] = section in text_lower
        
        return sections_found

    def _analyze_keywords(self, text, target_role, language):
        text_lower = text.lower()
        keyword_analysis = {}
        
        for category in self.tech_keywords.keys():
            keywords = self.tech_keywords[category][language] or []
            weights = self.tech_keywords[category].get('weights', {})
            found_keywords = []
            
            for kw in keywords:
                pattern = re.compile(r'\b' + re.escape(kw.replace('.', r'\.')) + r'\b', re.IGNORECASE)
                if pattern.search(text_lower):
                    found_keywords.append(kw)
            
            category_score = sum(weights.get(kw, 1.0) for kw in found_keywords)
            max_category_score = sum(weights.values()) if weights else len(keywords)
            
            keyword_analysis[category] = {
                'found': found_keywords,
                'count': len(found_keywords),
                'total': len(keywords),
                'percentage': 0.0 if not keywords else (len(found_keywords) / len(keywords)) * 100
            }
        
        # Analyse du rôle cible
        target_keywords = self.tech_keywords[target_role][language] or []
        target_weights = self.tech_keywords[target_role].get('weights', {})
        target_found = [kw for kw in target_keywords if re.search(r'\b' + re.escape(kw.replace('.', r'\.')) + r'\b', text_lower, re.IGNORECASE)]
        target_score = sum(target_weights.get(kw, 1.0) for kw in target_found)
        max_target_score = sum(target_weights.values()) if target_weights else len(target_keywords)
        
        keyword_analysis['target_role_coverage'] = {
            'role': target_role,
            'found': len(target_found),
            'total': len(target_keywords),
            'percentage': 0.0 if not target_keywords else (len(target_found) / len(target_keywords)) * 100,
            'weighted_percentage': 0.0 if not max_target_score else (target_score / max_target_score) * 100
        }
        
        keyword_analysis[target_role] = {
            'found': target_found
        }
        
        return keyword_analysis

    def _find_quantified_results(self, text, language):
        patterns = self.quantified_patterns[language]
        quantified_results = []
        
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                result = match.group(0)
                impact_score = self._evaluate_quantified_impact(result, language)
                quantified_results.append({
                    'text': result,
                    'impact_score': impact_score
                })
        
        quantified_results.sort(key=lambda x: x['impact_score'], reverse=True)
        return quantified_results[:10]

    def _evaluate_quantified_impact(self, result, language):
        score = 1
        if '%' in result:
            score += 2
        numbers = re.findall(r'\d+', result)
        if numbers:
            max_number = max(map(int, numbers))
            if max_number > 1000:
                score += 2
            elif max_number > 100:
                score += 1
        return min(score, 5)

    def _analyze_soft_skills(self, text, language):
        text_lower = text.lower()
        skills = self.soft_skills[language]
        return [skill for skill in skills if skill in text_lower]

    def _analyze_readability(self, text, language):
        sentences = re.split(r'[.!?]+', text)
        words = re.findall(r'\b\w+\b', text)
        
        avg_sentence_length = len(words) / len(sentences) if sentences else 0
        avg_word_length = sum(len(word) for word in words) / len(words) if words else 0
        readability_score = max(0, 100 - (avg_sentence_length * 1.5 + avg_word_length * 10))
        
        return {
            'sentence_count': len(sentences),
            'word_count': len(words),
            'avg_sentence_length': round(avg_sentence_length, 1),
            'avg_word_length': round(avg_word_length, 1),
            'readability_score': round(readability_score, 1)
        }

    def _analyze_experience(self, text, language):
        experience_patterns = {
            'fr': r'(\d+)\s*(ans?|années?)\s*d\'?expérience',
            'en': r'(\d+)\s*(years?)\s*experience'
        }
        
        pattern = experience_patterns[language]
        matches = re.findall(pattern, text, re.IGNORECASE)
        
        years = max([int(match[0]) for match in matches]) if matches else 0
        
        return {
            'years_experience': years,
            'experience_level': self._get_experience_level(years)
        }

    def _get_experience_level(self, years):
        if years >= 8:
            return 'expert'
        elif years >= 5:
            return 'senior'
        elif years >= 2:
            return 'mid-level'
        elif years > 0:
            return 'junior'
        else:
            return 'entry-level'

    def _calculate_detailed_scores(self, analysis, target_role):
        scores = {}
        
        section_count = sum(analysis['section_completeness'].values())
        scores['sections'] = (section_count / len(analysis['section_completeness'])) * 25
        
        target_coverage = analysis['keyword_analysis']['target_role_coverage']
        scores['keywords'] = (target_coverage['weighted_percentage'] / 100) * 35
        
        quant_count = len(analysis['quantified_results'])
        quant_impact = sum(r['impact_score'] for r in analysis['quantified_results'])
        scores['quantified'] = min((quant_count * 2 + quant_impact * 0.5), 20)
        
        scores['soft_skills'] = min(len(analysis['soft_skills_found']) * 2, 10)
        
        readability = analysis['readability_metrics']['readability_score']
        scores['readability'] = (readability / 100) * 10
        
        scores['overall'] = sum(scores.values())
        
        return scores

    def _generate_advanced_recommendations(self, resume_text, analysis, target_role, language):
        recommendations = []
        
        messages = {
            'fr': {
                'add_section': "Ajouter une section '{}'",
                'add_keywords': "Renforcer les compétences {}: {}",
                'more_quantified': "Ajouter des résultats chiffrés ({} trouvés, cible: 3-5)",
                'soft_skills': "Ajouter des compétences douces ({} trouvées)",
                'improve_ats': "Améliorer la compatibilité ATS: {}"
            },
            'en': {
                'add_section': "Add '{}' section",
                'add_keywords': "Strengthen {} skills: {}",
                'more_quantified': "Add quantified results ({} found, target: 3-5)",
                'soft_skills': "Add soft skills ({} found)",
                'improve_ats': "Improve ATS compatibility: {}"
            }
        }
        
        msg = messages[language]
        
        # Section completeness recommendations
        for section, present in analysis['section_completeness'].items():
            if not present:
                recommendations.append({
                    'type': 'section',
                    'priority': 'high',
                    'message': msg['add_section'].format(section.upper())
                })
        
        # Keyword recommendations
        target_keywords = self.tech_keywords[target_role][language]
        found_target_keywords = analysis['keyword_analysis'][target_role]['found']
        missing_keywords = [kw for kw in target_keywords if kw not in found_target_keywords]
        
        if missing_keywords:
            priority = 'high' if len(missing_keywords) > 5 else 'medium'
            recommendations.append({
                'type': 'keywords',
                'priority': priority,
                'message': msg['add_keywords'].format(target_role, ', '.join(missing_keywords[:5]))
            })
        
        # Role-specific keyword tips
        for kw in missing_keywords[:3]:
            tip = self.role_specific_tips.get(target_role, {}).get(kw, f"Include {kw} in your resume")
            recommendations.append({
                'type': 'keyword_tip',
                'priority': 'medium',
                'message': tip
            })
        
        # Quantified results recommendations
        quant_count = len(analysis['quantified_results'])
        if quant_count < 3:
            recommendations.append({
                'type': 'quantified',
                'priority': 'high',
                'message': msg['more_quantified'].format(quant_count)
            })
        
        # Soft skills recommendations
        soft_skills_count = len(analysis['soft_skills_found'])
        if soft_skills_count < 3:
            recommendations.append({
                'type': 'soft_skills',
                'priority': 'medium',
                'message': msg['soft_skills'].format(soft_skills_count)
            })
        
        # ATS score recommendations
        if analysis['ats_score'] < 80:
            ats_recommendations = []
            if analysis['keyword_analysis']['target_role_coverage']['percentage'] < 70:
                ats_recommendations.append("ajouter plus de mots-clés pertinents" if language == 'fr' else "add more relevant keywords")
            if sum(analysis['section_completeness'].values()) < len(analysis['section_completeness']):
                ats_recommendations.append("inclure toutes les sections clés" if language == 'fr' else "include all key sections")
            if re.search(r'[\x00-\x08\x0B\x0C\x0E-\x1F]', resume_text):
                ats_recommendations.append("supprimer les caractères non imprimables" if language == 'fr' else "remove non-printable characters")
            if not any(re.search(p, resume_text) for p in self.contact_patterns[language]):
                ats_recommendations.append("ajouter des informations de contact claires" if language == 'fr' else "add clear contact information")
            
            recommendations.append({
                'type': 'ats',
                'priority': 'high' if analysis['ats_score'] < 60 else 'medium',
                'message': msg['improve_ats'].format(", ".join(ats_recommendations))
            })
        
        priority_order = {'high': 3, 'medium': 2, 'low': 1}
        recommendations.sort(key=lambda x: priority_order[x['priority']], reverse=True)
        
        return recommendations

    def generate_comprehensive_report(self, analysis):
        """Generate a comprehensive text report of the analysis"""
        language = analysis['language']
        target_role = analysis['target_role']
        
        report_lines = []
        
        # Header
        report_lines.append(f"{'='*50}")
        report_lines.append(f"{'Rapport d\'Analyse de CV' if language == 'fr' else 'Resume Analysis Report'}")
        report_lines.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"Poste cible: {target_role if language == 'fr' else target_role}")
        report_lines.append(f"Langue: {'Français' if language == 'fr' else 'English'}")
        report_lines.append(f"{'='*50}\n")

        # Scores
        report_lines.append(f"{'Scores' if language == 'fr' else 'Scores'}")
        report_lines.append(f"Score Global: {analysis['score']:.1f}/100")
        report_lines.append(f"Score ATS: {analysis['ats_score']:.1f}/100")
        report_lines.append(f"Détaillé:")
        for metric, score in analysis['detailed_scores'].items():
            report_lines.append(f"  {metric.capitalize()}: {score:.1f}")
        report_lines.append("")

        # Cross-role compatibility
        report_lines.append(f"{'Compatibilité avec d\'autres rôles' if language == 'fr' else 'Cross-Role Compatibility'}")
        for category, data in analysis['keyword_analysis'].items():
            if category not in ['target_role_coverage', analysis['target_role']]:
                report_lines.append(f"  {category.capitalize()}: {data['percentage']:.1f}% ({data['count']}/{data['total']} compétences)")
        report_lines.append("")

        # Sections
        report_lines.append(f"{'Sections Présentes' if language == 'fr' else 'Sections Present'}")
        for section, present in analysis['section_completeness'].items():
            status = 'Présent' if present else 'Absent' if language == 'fr' else 'Present' if present else 'Absent'
            report_lines.append(f"  {section.capitalize()}: {status}")
        report_lines.append("")

        # Keywords
        report_lines.append(f"{'Compétences Techniques' if language == 'fr' else 'Technical Skills'}")
        target_coverage = analysis['keyword_analysis']['target_role_coverage']
        report_lines.append(f"  {target_role.capitalize()} ({target_coverage['found']}/{target_coverage['total']} compétences trouvées, {target_coverage['percentage']:.1f}%):")
        found_keywords = analysis['keyword_analysis'][target_role]['found']
        report_lines.append(f"    Compétences trouvées: {', '.join(found_keywords) if found_keywords else 'Aucune'}")
        missing_keywords = [kw for kw in self.tech_keywords[target_role][language] if kw not in found_keywords]
        report_lines.append(f"    Compétences manquantes: {', '.join(missing_keywords) if missing_keywords else 'Aucune'}")
        report_lines.append("")

        # Quantified Results
        report_lines.append(f"{'Résultats Chiffrés' if language == 'fr' else 'Quantified Results'}")
        for result in analysis['quantified_results']:
            report_lines.append(f"  - {result['text']} (Impact: {result['impact_score']}/5)")
        if not analysis['quantified_results']:
            report_lines.append("  Aucun résultat chiffré trouvé")
        report_lines.append("")

        # Soft Skills
        report_lines.append(f"{'Compétences Douces' if language == 'fr' else 'Soft Skills'}")
        report_lines.append(f"  Compétences trouvées: {', '.join(analysis['soft_skills_found']) if analysis['soft_skills_found'] else 'Aucune'}")
        report_lines.append("")

        # Experience
        report_lines.append(f"{'Expérience' if language == 'fr' else 'Experience'}")
        report_lines.append(f"  Années d'expérience: {analysis['experience_analysis']['years_experience']}")
        report_lines.append(f"  Niveau: {analysis['experience_analysis']['experience_level'].capitalize()}")
        report_lines.append("")

        # Readability
        report_lines.append(f"{'Lisibilité' if language == 'fr' else 'Readability'}")
        report_lines.append(f"  Nombre de mots: {analysis['readability_metrics']['word_count']}")
        report_lines.append(f"  Nombre de phrases: {analysis['readability_metrics']['sentence_count']}")
        report_lines.append(f"  Longueur moyenne des phrases: {analysis['readability_metrics']['avg_sentence_length']:.1f} mots")
        report_lines.append(f"  Score de lisibilité: {analysis['readability_metrics']['readability_score']:.1f}/100")
        report_lines.append("")

        # Recommendations
        report_lines.append(f"{'Recommandations' if language == 'fr' else 'Recommendations'}")
        for rec in analysis['recommendations']:
            report_lines.append(f"  - {rec['message']} (Priorité: {rec['priority'].capitalize()})")
        if not analysis['recommendations']:
            report_lines.append("  Aucune recommandation - CV bien optimisé!")
        report_lines.append("")

        report_lines.append(f"{'='*50}")
        return "\n".join(report_lines)

app = Flask(__name__)
CORS(app)
analyzer = AdvancedResumeAnalyzer()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze-text', methods=['POST'])
def analyze_text():
    try:
        data = request.get_json()
        resume_text = data.get('text', '')
        target_role = data.get('target_role', 'backend')
        
        if not resume_text.strip():
            return jsonify({'success': False, 'error': 'Texte du CV vide ou invalide'})
        
        analysis = analyzer.analyze_resume(resume_text, target_role)
        return jsonify(analysis)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/pre-analyze', methods=['POST'])
def pre_analyze():
    try:
        data = request.get_json()
        resume_text = data.get('text', '')
        target_role = data.get('target_role', 'backend')
        
        if not resume_text.strip():
            return jsonify({'success': False, 'error': 'Texte du CV vide'})
        
        language = analyzer.detect_language(resume_text)
        keyword_analysis = analyzer._analyze_keywords(resume_text, target_role, language)
        section_completeness = analyzer._check_sections(resume_text, language)
        ats_compatible = any(re.search(p, resume_text) for p in analyzer.contact_patterns[language]) and \
                        not re.search(r'[\x00-\x08\x0B\x0C\x0E-\x1F]', resume_text)
        
        return jsonify({
            'success': True,
            'language': language,
            'keyword_analysis': keyword_analysis,
            'sections': {
                'found': sum(section_completeness.values()),
                'total': len(section_completeness),
                'missing': [k for k, v in section_completeness.items() if not v]
            },
            'ats': {'compatible': ats_compatible}
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/generate-report', methods=['POST'])
def generate_report():
    try:
        data = request.get_json()
        analysis = data.get('analysis')
        if not analysis:
            return jsonify({'success': False, 'error': 'Aucune analyse fournie'})
        
        report = analyzer.generate_comprehensive_report(analysis)
        return jsonify({'success': True, 'report': report})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True)