"""
NLP analysis module for Meeting Companion.
Extracts insights, sentiment, and structured information from meeting transcripts.
"""

import os
import json
import openai
from typing import Dict, List, Tuple, Optional
import logging
import re
from datetime import datetime
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
from transformers import pipeline
import torch

logger = logging.getLogger(__name__)

class NLPAnalyzer:
    """Handles NLP analysis of meeting transcripts."""
    
    def __init__(self, openai_api_key: str = None):
        """
        Initialize the NLP analyzer.
        
        Args:
            openai_api_key: OpenAI API key for GPT-4 analysis
        """
        self.openai_api_key = openai_api_key
        if openai_api_key:
            openai.api_key = openai_api_key
        
        # Initialize sentiment analyzers
        self._setup_sentiment_analyzers()
        
        # Initialize NLTK data
        self._setup_nltk()
    
    def _setup_sentiment_analyzers(self):
        """Setup sentiment analysis models."""
        try:
            # VADER sentiment analyzer
            self.vader_analyzer = SentimentIntensityAnalyzer()
            
            # Hugging Face sentiment pipeline
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                return_all_scores=True
            )
            
            logger.info("Sentiment analyzers initialized successfully")
        except Exception as e:
            logger.error(f"Failed to setup sentiment analyzers: {e}")
            self.vader_analyzer = None
            self.sentiment_pipeline = None
    
    def _setup_nltk(self):
        """Download required NLTK data."""
        try:
            nltk.download('vader_lexicon', quiet=True)
            nltk.download('punkt', quiet=True)
            nltk.download('stopwords', quiet=True)
            logger.info("NLTK data downloaded successfully")
        except Exception as e:
            logger.error(f"Failed to download NLTK data: {e}")
    
    def analyze_with_gpt4(self, transcript: str, segments: List[Dict] = None) -> Dict:
        """
        Analyze transcript using GPT-4 for structured insights.
        
        Args:
            transcript: Full transcript text
            segments: List of segments with speaker information
            
        Returns:
            Dictionary with structured analysis results
        """
        try:
            if not self.openai_api_key:
                logger.warning("OpenAI API key not provided, skipping GPT-4 analysis")
                return {}
            
            logger.info("Analyzing transcript with GPT-4")
            
            # Prepare context for GPT-4
            context = f"""
            Analyze the following meeting transcript and extract structured information:
            
            TRANSCRIPT:
            {transcript}
            
            Please provide a JSON response with the following structure:
            {{
                "summary": "Brief meeting summary (2-3 sentences)",
                "key_decisions": [
                    {{
                        "decision": "Description of decision made",
                        "context": "Brief context",
                        "speaker": "Speaker who made the decision (if identifiable)"
                    }}
                ],
                "action_items": [
                    {{
                        "task": "Description of task",
                        "assignee": "Person responsible (if mentioned)",
                        "deadline": "Deadline if mentioned",
                        "priority": "high/medium/low",
                        "context": "Additional context"
                    }}
                ],
                "concerns_blockers": [
                    {{
                        "issue": "Description of concern or blocker",
                        "speaker": "Speaker who raised it",
                        "severity": "high/medium/low"
                    }}
                ],
                "follow_ups": [
                    {{
                        "meeting": "Description of follow-up meeting",
                        "purpose": "Purpose of the meeting",
                        "suggested_time": "Suggested time if mentioned"
                    }}
                ],
                "topics": ["List of main topics discussed"],
                "participants": ["List of identified participants"]
            }}
            """
            
            from openai import OpenAI
            client = OpenAI(api_key=self.openai_api_key)
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert meeting analyst. Extract structured information from meeting transcripts. Always respond with valid JSON."},
                    {"role": "user", "content": context}
                ],
                temperature=0.3,
                max_tokens=2000
            )
            
            # Parse JSON response
            analysis_text = response.choices[0].message.content.strip()
            
            # Clean up the response to extract JSON
            if "```json" in analysis_text:
                analysis_text = analysis_text.split("```json")[1].split("```")[0]
            elif "```" in analysis_text:
                analysis_text = analysis_text.split("```")[1].split("```")[0]
            
            analysis_result = json.loads(analysis_text)
            
            logger.info("GPT-4 analysis completed successfully")
            return analysis_result
            
        except Exception as e:
            logger.error(f"Failed to analyze with GPT-3.5: {e}")
            # Generate basic summary from transcript
            return self._generate_fallback_summary(transcript)
    
    def _generate_fallback_summary(self, transcript: str) -> Dict:
        """Generate a contextual summary by analyzing the actual transcript content."""
        try:
            # Extract basic information from transcript
            lines = [line.strip() for line in transcript.split('\n') if line.strip()]
            word_count = len(transcript.split())
            
            # Analyze transcript content for better summary
            transcript_lower = transcript.lower()
            
            # Extract meeting type from content
            meeting_type = self._extract_meeting_type(transcript_lower)
            
            # Extract participants from transcript
            participants = self._extract_participants(transcript)
            
            # Extract topics from content
            topics = self._extract_topics(transcript_lower)
            
            # Extract decisions from content
            decisions = self._extract_decisions(transcript)
            
            # Extract action items from content
            actions = self._extract_actions(transcript)
            
            # Generate contextual summary
            summary = self._generate_contextual_summary(transcript, meeting_type, participants, topics, word_count)
            
            return {
                "summary": summary,
                "key_decisions": decisions,
                "action_items": actions,
                "concerns": [],
                "follow_ups": [],
                "topics": topics[:10],
                "participants": participants
            }
        except Exception as e:
            logger.error(f"Failed to generate fallback summary: {e}")
            return {
                "summary": "Unable to generate summary due to processing error.",
                "key_decisions": [],
                "action_items": [],
                "concerns": [],
                "follow_ups": [],
                "topics": [],
                "participants": []
            }
    
    def _extract_meeting_type(self, transcript_lower: str) -> str:
        """Extract meeting type from transcript content."""
        if any(word in transcript_lower for word in ['committee of the whole', 'council meeting', 'municipal']):
            return "Municipal Council Meeting"
        elif any(word in transcript_lower for word in ['board meeting', 'board of directors', 'executive']):
            return "Board Meeting"
        elif any(word in transcript_lower for word in ['team meeting', 'department', 'staff meeting']):
            return "Team Meeting"
        elif any(word in transcript_lower for word in ['client meeting', 'customer', 'sales meeting']):
            return "Client Meeting"
        elif any(word in transcript_lower for word in ['interview', 'interviewer', 'candidate']):
            return "Interview"
        elif any(word in transcript_lower for word in ['conference', 'presentation', 'seminar']):
            return "Conference/Presentation"
        else:
            return "Business Meeting"
    
    def _extract_participants(self, transcript: str) -> list:
        """Extract participant names from transcript."""
        participants = set()
        lines = transcript.split('\n')
        
        # Look for speaker patterns
        for line in lines:
            if ':' in line and len(line.split(':')[0].strip()) < 50:
                speaker = line.split(':')[0].strip()
                if len(speaker) > 2 and not speaker.lower() in ['unknown', 'speaker', 'participant', 'user']:
                    participants.add(speaker)
        
        # Look for common titles and names
        titles = ['mayor', 'councilor', 'director', 'manager', 'chair', 'president', 'dr.', 'mr.', 'ms.', 'mrs.']
        for line in lines:
            for title in titles:
                if title in line.lower():
                    words = line.split()
                    for i, word in enumerate(words):
                        if title in word.lower():
                            if i > 0 and len(words[i-1]) > 2:
                                participants.add(words[i-1].title())
                            elif i < len(words)-1 and len(words[i+1]) > 2:
                                participants.add(words[i+1].title())
                            break
        
        return list(participants) if participants else ["Unknown Speaker"]
    
    def _extract_topics(self, transcript_lower: str) -> list:
        """Extract key topics from transcript content."""
        topics = set()
        
        # Common meeting topics
        topic_keywords = {
            'budget': ['budget', 'financial', 'funding', 'cost', 'expense', 'money'],
            'development': ['development', 'construction', 'building', 'project', 'planning'],
            'policy': ['policy', 'regulation', 'rule', 'guideline', 'procedure'],
            'agenda': ['agenda', 'item', 'topic', 'discussion', 'matter'],
            'motion': ['motion', 'proposal', 'resolution', 'vote', 'voting'],
            'planning': ['planning', 'strategy', 'plan', 'future', 'roadmap'],
            'safety': ['safety', 'security', 'emergency', 'risk', 'hazard'],
            'community': ['community', 'public', 'resident', 'citizen', 'local'],
            'technology': ['technology', 'digital', 'software', 'system', 'tech'],
            'education': ['education', 'school', 'learning', 'training', 'course'],
            'health': ['health', 'medical', 'healthcare', 'wellness', 'treatment'],
            'environment': ['environment', 'environmental', 'sustainability', 'green', 'climate']
        }
        
        for topic, keywords in topic_keywords.items():
            if any(keyword in transcript_lower for keyword in keywords):
                topics.add(topic.title())
        
        return list(topics)
    
    def _extract_decisions(self, transcript: str) -> list:
        """Extract key decisions from transcript content."""
        decisions = []
        lines = transcript.split('\n')
        
        # Look for meaningful decision patterns with context
        decision_patterns = [
            r'(?:we|the board|council|committee)\s+(?:decided|agreed|approved|rejected|voted|resolved)',
            r'(?:motion|resolution|proposal)\s+(?:passed|failed|approved|rejected)',
            r'(?:it was|we have|the board has)\s+(?:decided|agreed|approved|rejected)',
            r'(?:decision|vote|resolution)\s+(?:was|has been)\s+(?:made|passed|failed)',
            r'(?:unanimously|by majority|by vote)\s+(?:approved|rejected|passed|failed)'
        ]
        
        import re
        
        for i, line in enumerate(lines):
            line_lower = line.lower()
            
            # Check for decision patterns
            for pattern in decision_patterns:
                if re.search(pattern, line_lower):
                    # Extract speaker if available
                    speaker = "Unknown Speaker"
                    if ':' in line:
                        speaker = line.split(':')[0].strip()
                    
                    # Get context from surrounding lines
                    context_lines = []
                    start_idx = max(0, i-2)
                    end_idx = min(len(lines), i+3)
                    
                    for j in range(start_idx, end_idx):
                        if j != i and lines[j].strip():
                            context_lines.append(lines[j].strip())
                    
                    # Clean up the decision text
                    decision_text = line.split(':', 1)[1].strip() if ':' in line else line.strip()
                    
                    # Only include substantial, meaningful decisions
                    if (len(decision_text) > 20 and 
                        not any(phrase in decision_text.lower() for phrase in ['thank you', 'yeah', 'okay', 'right', 'sure', 'uh', 'um']) and
                        any(word in decision_text.lower() for word in ['budget', 'policy', 'project', 'plan', 'agreement', 'contract', 'proposal', 'funding', 'staff', 'department'])):
                        
                        context = " ".join(context_lines[:2]) if context_lines else "Decision made during meeting discussion"
                        
                        decisions.append({
                            "decision": decision_text[:150] + "..." if len(decision_text) > 150 else decision_text,
                            "context": context[:200] + "..." if len(context) > 200 else context,
                            "speaker": speaker
                        })
                        break
        
        # If no meaningful decisions found, look for general patterns
        if not decisions:
            for line in lines:
                line_lower = line.lower()
                if any(keyword in line_lower for keyword in ['budget approved', 'policy adopted', 'project approved', 'plan accepted', 'agreement reached']):
                    speaker = "Unknown Speaker"
                    if ':' in line:
                        speaker = line.split(':')[0].strip()
                    
                    decision_text = line.split(':', 1)[1].strip() if ':' in line else line.strip()
                    if len(decision_text) > 15:
                        decisions.append({
                            "decision": decision_text[:150] + "..." if len(decision_text) > 150 else decision_text,
                            "context": "Key decision made during meeting",
                            "speaker": speaker
                        })
        
        return decisions[:3]  # Limit to top 3 meaningful decisions
    
    def _extract_actions(self, transcript: str) -> list:
        """Extract action items from transcript content."""
        actions = []
        lines = transcript.split('\n')
        
        # Look for meaningful action patterns
        action_patterns = [
            r'(?:we need to|we should|we will|we must|we have to)\s+(?:review|prepare|implement|complete|submit|follow up)',
            r'(?:action item|next step|follow up|task)\s*:?\s*(.+?)(?:\.|$|by|due)',
            r'(?:assign|delegate|responsible for)\s+(.+?)(?:\.|$|by|due)',
            r'(?:deadline|due date|by)\s+(.+?)(?:\.|$|for|to)',
            r'(?:please|can you|could you)\s+(.+?)(?:\.|$|by|due)',
            r'(?:will|should|need to)\s+(?:be|get|have)\s+(?:done|completed|finished|submitted)'
        ]
        
        import re
        
        for i, line in enumerate(lines):
            line_lower = line.lower()
            
            # Check for action patterns
            for pattern in action_patterns:
                match = re.search(pattern, line_lower)
                if match:
                    # Extract speaker if available
                    speaker = "Unknown Speaker"
                    if ':' in line:
                        speaker = line.split(':')[0].strip()
                    
                    # Get the action text
                    action_text = match.group(1) if match.groups() else line.split(':', 1)[1].strip() if ':' in line else line.strip()
                    
                    # Only include substantial, meaningful actions
                    if (len(action_text) > 15 and 
                        not any(phrase in action_text.lower() for phrase in ['thank you', 'yeah', 'okay', 'right', 'sure', 'uh', 'um', 'hello', 'hi']) and
                        any(word in action_text.lower() for word in ['review', 'prepare', 'implement', 'complete', 'submit', 'follow', 'update', 'report', 'meeting', 'document', 'budget', 'plan', 'proposal'])):
                        
                        # Try to extract assignee and deadline from context
                        assignee = speaker
                        deadline = "Not specified"
                        
                        # Look for assignee patterns
                        if 'assign' in line_lower or 'responsible' in line_lower:
                            assignee_match = re.search(r'(?:assign|responsible for)\s+([^,\.]+)', line_lower)
                            if assignee_match:
                                assignee = assignee_match.group(1).strip()
                        
                        # Look for deadline patterns
                        deadline_match = re.search(r'(?:by|due|deadline)\s+([^,\.]+)', line_lower)
                        if deadline_match:
                            deadline = deadline_match.group(1).strip()
                        
                        actions.append({
                            "task": action_text[:150] + "..." if len(action_text) > 150 else action_text,
                            "assignee": assignee,
                            "priority": "Medium",
                            "deadline": deadline
                        })
                        break
        
        # If no meaningful actions found, look for general patterns
        if not actions:
            for line in lines:
                line_lower = line.lower()
                if any(keyword in line_lower for keyword in ['review and report', 'prepare presentation', 'submit proposal', 'follow up with', 'schedule meeting', 'update budget']):
                    speaker = "Unknown Speaker"
                    if ':' in line:
                        speaker = line.split(':')[0].strip()
                    
                    action_text = line.split(':', 1)[1].strip() if ':' in line else line.strip()
                    if len(action_text) > 15:
                        actions.append({
                            "task": action_text[:150] + "..." if len(action_text) > 150 else action_text,
                            "assignee": speaker,
                            "priority": "Medium",
                            "deadline": "Not specified"
                        })
        
        return actions[:3]  # Limit to top 3 meaningful actions
    
    def _generate_contextual_summary(self, transcript: str, meeting_type: str, participants: list, topics: list, word_count: int) -> str:
        """Generate a contextual summary based on actual transcript content."""
        import re
        
        # Extract key information from transcript
        transcript_lower = transcript.lower()
        
        # Extract main discussion points
        main_points = self._extract_main_discussion_points(transcript)
        
        # Extract outcomes and conclusions
        outcomes = self._extract_outcomes(transcript)
        
        # Build intelligent contextual summary
        summary_parts = []
        
        # Meeting context
        if participants and len(participants) > 1:
            summary_parts.append(f"This {meeting_type.lower()} involved {', '.join(participants[:3])}{' and others' if len(participants) > 3 else ''}.")
        else:
            summary_parts.append(f"This was a {meeting_type.lower()}.")
        
        # Duration and scope
        duration_minutes = word_count // 200  # Rough estimate: 200 words per minute
        summary_parts.append(f"The meeting lasted approximately {duration_minutes} minutes with {word_count} words of discussion.")
        
        # Main discussion points
        if main_points:
            summary_parts.append(f"The primary focus was on {', '.join(main_points[:3])}.")
        
        # Key topics
        if topics:
            summary_parts.append(f"Key areas covered included: {', '.join(topics[:4])}.")
        
        # Meeting structure and process
        if 'motion' in transcript_lower or 'vote' in transcript_lower:
            summary_parts.append("The meeting followed formal procedures with motions, discussions, and voting.")
        elif 'agenda' in transcript_lower:
            summary_parts.append("The meeting followed a structured agenda with organized discussion points.")
        elif 'presentation' in transcript_lower or 'report' in transcript_lower:
            summary_parts.append("The meeting included presentations and reports followed by discussion.")
        else:
            summary_parts.append("The meeting involved structured discussion and collaborative decision-making.")
        
        # Outcomes and conclusions
        if outcomes:
            summary_parts.append(f"Key outcomes included: {', '.join(outcomes[:2])}.")
        elif 'action' in transcript_lower or 'task' in transcript_lower:
            summary_parts.append("The meeting concluded with specific action items and follow-up tasks.")
        else:
            summary_parts.append("The meeting concluded with discussion points and next steps.")
        
        return " ".join(summary_parts)
    
    def _extract_main_discussion_points(self, transcript: str) -> list:
        """Extract main discussion points from transcript."""
        points = []
        transcript_lower = transcript.lower()
        
        # Look for main discussion topics
        discussion_keywords = {
            'budget': ['budget', 'financial', 'funding', 'cost', 'expense', 'revenue'],
            'policy': ['policy', 'regulation', 'rule', 'guideline', 'procedure', 'standard'],
            'project': ['project', 'initiative', 'program', 'plan', 'strategy'],
            'staff': ['staff', 'personnel', 'hiring', 'training', 'development'],
            'infrastructure': ['infrastructure', 'facility', 'building', 'construction', 'maintenance'],
            'community': ['community', 'public', 'resident', 'citizen', 'outreach'],
            'technology': ['technology', 'digital', 'system', 'software', 'upgrade']
        }
        
        for topic, keywords in discussion_keywords.items():
            if any(keyword in transcript_lower for keyword in keywords):
                points.append(topic.title())
        
        return points[:5]
    
    def _extract_outcomes(self, transcript: str) -> list:
        """Extract key outcomes and conclusions from transcript."""
        outcomes = []
        transcript_lower = transcript.lower()
        
        # Look for outcome patterns
        outcome_patterns = [
            r'(?:agreed|decided|concluded|resolved)\s+(?:to|that)\s+(.+?)(?:\.|$)',
            r'(?:outcome|result|conclusion)\s*:?\s*(.+?)(?:\.|$)',
            r'(?:we will|we have|we are)\s+(.+?)(?:\.|$)',
            r'(?:next steps|action plan|follow up)\s*:?\s*(.+?)(?:\.|$)'
        ]
        
        import re
        
        for pattern in outcome_patterns:
            matches = re.findall(pattern, transcript_lower)
            for match in matches:
                if len(match) > 10 and not any(phrase in match for phrase in ['thank you', 'yeah', 'okay', 'right']):
                    outcomes.append(match.strip().capitalize())
        
        return outcomes[:3]
    
    def analyze_sentiment(self, text: str) -> Dict:
        """
        Analyze sentiment of text using multiple models.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with sentiment scores
        """
        try:
            sentiment_result = {
                "vader": {},
                "roberta": {},
                "overall": "neutral"
            }
            
            # VADER sentiment analysis
            if self.vader_analyzer:
                vader_scores = self.vader_analyzer.polarity_scores(text)
                sentiment_result["vader"] = vader_scores
                
                # Determine overall sentiment from VADER
                if vader_scores["compound"] >= 0.05:
                    sentiment_result["overall"] = "positive"
                elif vader_scores["compound"] <= -0.05:
                    sentiment_result["overall"] = "negative"
                else:
                    sentiment_result["overall"] = "neutral"
            
            # RoBERTa sentiment analysis
            if self.sentiment_pipeline:
                roberta_scores = self.sentiment_pipeline(text)
                sentiment_result["roberta"] = roberta_scores
            
            return sentiment_result
            
        except Exception as e:
            logger.error(f"Failed to analyze sentiment: {e}")
            return {"overall": "neutral", "vader": {}, "roberta": {}}
    
    def analyze_speaker_sentiment(self, segments: List[Dict]) -> Dict:
        """
        Analyze sentiment for each speaker across segments.
        
        Args:
            segments: List of segments with speaker and text information
            
        Returns:
            Dictionary with speaker sentiment analysis
        """
        try:
            logger.info("Analyzing speaker sentiment")
            
            speaker_sentiment = {}
            
            for segment in segments:
                speaker = segment.get("speaker", "Unknown")
                text = segment.get("text", "")
                
                if not text.strip():
                    continue
                
                # Analyze sentiment for this segment
                sentiment = self.analyze_sentiment(text)
                
                if speaker not in speaker_sentiment:
                    speaker_sentiment[speaker] = {
                        "segments": [],
                        "overall_sentiment": "neutral",
                        "sentiment_trend": [],
                        "total_segments": 0,
                        "positive_segments": 0,
                        "negative_segments": 0,
                        "neutral_segments": 0
                    }
                
                # Add segment sentiment
                segment_sentiment = {
                    "start": segment.get("start", 0),
                    "end": segment.get("end", 0),
                    "text": text,
                    "sentiment": sentiment["overall"],
                    "confidence": sentiment.get("vader", {}).get("compound", 0)
                }
                
                speaker_sentiment[speaker]["segments"].append(segment_sentiment)
                speaker_sentiment[speaker]["sentiment_trend"].append({
                    "time": segment.get("start", 0),
                    "sentiment": sentiment["overall"],
                    "confidence": sentiment.get("vader", {}).get("compound", 0)
                })
                
                # Update counters
                speaker_sentiment[speaker]["total_segments"] += 1
                if sentiment["overall"] == "positive":
                    speaker_sentiment[speaker]["positive_segments"] += 1
                elif sentiment["overall"] == "negative":
                    speaker_sentiment[speaker]["negative_segments"] += 1
                else:
                    speaker_sentiment[speaker]["neutral_segments"] += 1
            
            # Calculate overall sentiment for each speaker
            for speaker, data in speaker_sentiment.items():
                if data["total_segments"] > 0:
                    positive_ratio = data["positive_segments"] / data["total_segments"]
                    negative_ratio = data["negative_segments"] / data["total_segments"]
                    
                    if positive_ratio > negative_ratio and positive_ratio > 0.4:
                        data["overall_sentiment"] = "positive"
                    elif negative_ratio > positive_ratio and negative_ratio > 0.4:
                        data["overall_sentiment"] = "negative"
                    else:
                        data["overall_sentiment"] = "neutral"
            
            logger.info(f"Analyzed sentiment for {len(speaker_sentiment)} speakers")
            return speaker_sentiment
            
        except Exception as e:
            logger.error(f"Failed to analyze speaker sentiment: {e}")
            return {}
    
    def extract_keywords(self, text: str, max_keywords: int = 20) -> List[str]:
        """
        Extract keywords from text.
        
        Args:
            text: Text to extract keywords from
            max_keywords: Maximum number of keywords to return
            
        Returns:
            List of keywords
        """
        try:
            # Simple keyword extraction using frequency
            words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
            
            # Remove common stop words
            stop_words = {'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'had', 'her', 'was', 'one', 'our', 'out', 'day', 'get', 'has', 'him', 'his', 'how', 'its', 'may', 'new', 'now', 'old', 'see', 'two', 'way', 'who', 'boy', 'did', 'man', 'men', 'put', 'say', 'she', 'too', 'use'}
            
            # Count word frequencies
            word_freq = {}
            for word in words:
                if word not in stop_words and len(word) > 3:
                    word_freq[word] = word_freq.get(word, 0) + 1
            
            # Sort by frequency and return top keywords
            keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
            return [word for word, freq in keywords[:max_keywords]]
            
        except Exception as e:
            logger.error(f"Failed to extract keywords: {e}")
            return []
    
    def analyze_meeting(self, transcript: str, segments: List[Dict] = None) -> Dict:
        """
        Perform comprehensive meeting analysis.
        
        Args:
            transcript: Full transcript text
            segments: List of segments with speaker information
            
        Returns:
            Dictionary with complete analysis results
        """
        try:
            logger.info("Starting comprehensive meeting analysis")
            
            analysis_result = {
                "timestamp": datetime.now().isoformat(),
                "transcript_length": len(transcript),
                "word_count": len(transcript.split()),
                "gpt4_analysis": {},
                "sentiment_analysis": {},
                "keywords": [],
                "speaker_analysis": {}
            }
            
            # GPT-4 analysis
            if self.openai_api_key:
                analysis_result["gpt4_analysis"] = self.analyze_with_gpt4(transcript, segments)
            
            # Sentiment analysis
            analysis_result["sentiment_analysis"] = self.analyze_sentiment(transcript)
            
            # Keyword extraction
            analysis_result["keywords"] = self.extract_keywords(transcript)
            
            # Speaker sentiment analysis
            if segments:
                analysis_result["speaker_analysis"] = self.analyze_speaker_sentiment(segments)
            
            logger.info("Meeting analysis completed successfully")
            return analysis_result
            
        except Exception as e:
            logger.error(f"Failed to analyze meeting: {e}")
            return {"error": str(e)}

