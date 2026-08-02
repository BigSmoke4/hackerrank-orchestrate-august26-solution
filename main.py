import pandas as pd
import numpy as np
from datetime import datetime, time
import re
import os
from typing import Dict, List, Tuple, Optional

class MessageRouter:
    def __init__(self, dataset_path: str):
        self.dataset_path = dataset_path
        self.load_data()
        
    def load_data(self):
        """Load all required datasets"""
        self.messages = pd.read_csv(os.path.join(self.dataset_path, 'messages.csv'))
        self.users = pd.read_csv(os.path.join(self.dataset_path, 'users.csv'))
        self.groups = pd.read_csv(os.path.join(self.dataset_path, 'groups.csv'))
        self.group_members = pd.read_csv(os.path.join(self.dataset_path, 'group_members.csv'))
        self.business_accounts = pd.read_csv(os.path.join(self.dataset_path, 'business_accounts.csv'))
        self.user_business_history = pd.read_csv(os.path.join(self.dataset_path, 'user_business_history.csv'))
        self.message_history = pd.read_csv(os.path.join(self.dataset_path, 'message_history.csv'))
        self.message_events = pd.read_csv(os.path.join(self.dataset_path, 'message_events.csv'))
        self.images = pd.read_csv(os.path.join(self.dataset_path, 'images.csv'))
        self.voice_notes = pd.read_csv(os.path.join(self.dataset_path, 'voice_notes.csv'))
        self.daily_notification_summary = pd.read_csv(os.path.join(self.dataset_path, 'daily_notification_summary.csv'))
        
        # Create lookup dictionaries
        self.users_dict = self.users.set_index('user_id').to_dict('index')
        self.groups_dict = self.groups.set_index('group_id').to_dict('index')
        self.business_dict = self.business_accounts.set_index('business_id').to_dict('index')
        
    def is_scam(self, text: str) -> Tuple[bool, str]:
        """Detect potential scam messages"""
        if not text:
            return False, ""
            
        scam_patterns = [
            r'OTP.*leak',
            r'verify.*now',
            r'account.*block',
            r'profile.*suspend',
            r'urgent.*action',
            r'confirm.*password',
            r'security.*alert',
            r'login.*code',
            r'account.*login',
            r'profile.*block',
            r'payment.*verify',
            r'click.*link.*verify',
            r'account.*expire',
            r'access.*expire',
            r'reply.*code',
            r'immediately.*otherwise',
            r'scan.*QR.*pay',
        ]
        
        text_lower = text.lower()
        for pattern in scam_patterns:
            if re.search(pattern, text_lower):
                return True, f"Scam pattern detected: {pattern}"
        return False, ""
    
    def is_urgent_personal(self, text: str, has_direct_mention: bool = False) -> Tuple[bool, str]:
        """Detect urgent personal messages requiring immediate attention"""
        if not text:
            return has_direct_mention, "Direct mention in conversation" if has_direct_mention else ""
            
        urgent_patterns = [
            r'can you (call|come|join|help)',
            r'need.*quick.*help',
            r'urgent',
            r'asap',
            r'immediately',
            r'right now',
            r'deadline',
            r'escalation',
            r'critical',
            r'emergency',
        ]
        
        text_lower = text.lower()
        for pattern in urgent_patterns:
            if re.search(pattern, text_lower):
                return True, f"Urgent pattern detected: {pattern}"
        
        if has_direct_mention:
            return True, "Direct mention in conversation"
            
        return False, ""
    
    def is_promotion(self, text: str) -> Tuple[bool, str]:
        """Detect promotional content"""
        if not text:
            return False, ""
            
        promo_patterns = [
            r'%.*off',
            r'discount',
            r'sale',
            r'offer',
            r'deal',
            r'limited.*time',
            r'expires.*soon',
            r'promo.*code',
            r'buy.*now',
            r'order.*now',
            r'stock.*clearance',
            r'flash.*sale',
        ]
        
        text_lower = text.lower()
        for pattern in promo_patterns:
            if re.search(pattern, text_lower):
                return True, f"Promotional pattern detected: {pattern}"
        return False, ""
    
    def is_forward_chain(self, forwarded_count: int) -> Tuple[bool, str]:
        """Detect forwarded chain messages"""
        if forwarded_count >= 5:
            return True, f"High forward count: {forwarded_count}"
        return False, ""
    
    def is_greeting(self, text: str) -> Tuple[bool, str]:
        """Detect simple greetings"""
        if not text:
            return False, ""
            
        greeting_patterns = [
            r'good morning',
            r'good evening',
            r'good afternoon',
            r'hello',
            r'hi there',
            r'hope.*peaceful',
            r'sending.*good.*vibes',
            r'no need.*respond',
            r'just.*saying',
        ]
        
        text_lower = text.lower()
        for pattern in greeting_patterns:
            if re.search(pattern, text_lower):
                return True, f"Greeting pattern detected: {pattern}"
        return False, ""
    
    def get_user_engagement_score(self, user_id: str) -> float:
        """Calculate user engagement score based on recent activity"""
        if user_id not in self.users_dict:
            return 0.5
        
        user = self.users_dict[user_id]
        opened = user['messages_opened_30d']
        replied = user['messages_replied_30d']
        dismissed = user['notifications_dismissed_30d']
        
        if opened == 0:
            return 0.5
        
        engagement_score = (replied / opened) if opened > 0 else 0
        dismissal_rate = (dismissed / opened) if opened > 0 else 0
        
        # Normalize to 0-1 range
        return min(max(engagement_score - dismissal_rate * 0.5, 0), 1)
    
    def get_group_importance(self, group_id: str, user_id: str) -> Tuple[str, float]:
        """Determine group importance and user role"""
        if group_id not in self.groups_dict:
            return "unknown", 0.5
        
        group = self.groups_dict[group_id]
        group_type = group['group_type']
        
        # Check user's role in group
        user_member_data = self.group_members[
            (self.group_members['user_id'] == user_id) & 
            (self.group_members['group_id'] == group_id)
        ]
        
        if len(user_member_data) > 0:
            role = user_member_data.iloc[0]['role']
            is_muted = user_member_data.iloc[0]['group_muted_by_user']
            if is_muted:
                return "muted", 0.2
        else:
            role = "member"
        
        # High importance groups
        high_importance = ['coworker', 'school_group', 'society', 'college_faculty']
        medium_importance = ['family', 'friends', 'tech_community', 'caregiving']
        
        if group_type in high_importance:
            importance = 0.9 if role == 'admin' else 0.7
        elif group_type in medium_importance:
            importance = 0.8 if role == 'admin' else 0.6
        else:
            importance = 0.6 if role == 'admin' else 0.4
        
        return group_type, importance
    
    def is_business_verified(self, business_id: str) -> bool:
        """Check if business is verified"""
        if business_id not in self.business_dict:
            return False
        return self.business_dict[business_id]['verified'] == 1
    
    def has_user_business_relationship(self, user_id: str, business_id: str) -> bool:
        """Check if user has recent relationship with business"""
        relationship = self.user_business_history[
            (self.user_business_history['user_id'] == user_id) & 
            (self.user_business_history['business_id'] == business_id)
        ]
        return len(relationship) > 0
    
    def get_historical_evidence(self, user_id: str, message_text: str, conversation_type: str) -> List[str]:
        """Find relevant historical messages as evidence"""
        if not message_text:
            return []
            
        # Simple similarity check based on keywords
        keywords = re.findall(r'\b\w{4,}\b', message_text.lower())
        if not keywords:
            return []
        
        # Get user's message history
        user_history = self.message_history[self.message_history['user_id'] == user_id]
        
        if len(user_history) == 0:
            return []
        
        # Find messages with similar keywords
        evidence_ids = []
        for _, msg in user_history.iterrows():
            if pd.notna(msg['message_text']) and msg['message_text']:
                msg_text_lower = str(msg['message_text']).lower()
                matches = sum(1 for kw in keywords if kw in msg_text_lower)
                if matches >= 2:  # At least 2 keyword matches
                    evidence_ids.append(msg['message_id'])
                    if len(evidence_ids) >= 3:  # Limit to 3 evidence messages
                        break
        
        return evidence_ids
    
    def get_user_reaction_to_similar(self, user_id: str, message_text: str) -> Dict[str, int]:
        """Check how user reacted to similar messages in the past"""
        if not message_text:
            return {"opened": 0, "replied": 0, "dismissed": 0, "muted": 0, "reported": 0}
            
        evidence_ids = self.get_historical_evidence(user_id, message_text, "")
        
        if not evidence_ids:
            return {"opened": 0, "replied": 0, "dismissed": 0, "muted": 0, "reported": 0}
        
        reactions = self.message_events[
            self.message_events['message_id'].isin(evidence_ids) & 
            (self.message_events['user_id'] == user_id)
        ]
        
        if len(reactions) == 0:
            return {"opened": 0, "replied": 0, "dismissed": 0, "muted": 0, "reported": 0}
        
        return {
            "opened": int(reactions['opened'].sum()) if 'opened' in reactions.columns else 0,
            "replied": int(reactions['replied'].sum()) if 'replied' in reactions.columns else 0,
            "dismissed": int(reactions['dismissed'].sum()) if 'dismissed' in reactions.columns else 0,
            "muted": int(reactions['muted'].sum()) if 'muted' in reactions.columns else 0,
            "reported": int(reactions['reported'].sum()) if 'reported' in reactions.columns else 0,
        }
    
    def is_in_quiet_hours(self, user_id: str, message_time: str) -> bool:
        """Check if message was sent during user's quiet hours"""
        if user_id not in self.users_dict:
            return False
        
        user = self.users_dict[user_id]
        quiet_window = user['do_not_disturb_window']
        
        if pd.isna(quiet_window) or not quiet_window:
            return False
        
        try:
            start_str, end_str = quiet_window.split('-')
            start_time = datetime.strptime(start_str, '%H:%M').time()
            end_time = datetime.strptime(end_str, '%H:%M').time()
            
            msg_datetime = datetime.strptime(message_time, '%Y-%m-%d %H:%M')
            msg_time = msg_datetime.time()
            
            if start_time <= end_time:
                return start_time <= msg_time <= end_time
            else:  # Overnight window
                return msg_time >= start_time or msg_time <= end_time
        except:
            return False
    
    def route_message(self, message: pd.Series) -> Dict[str, str]:
        """Main routing logic for a single message"""
        message_id = message['message_id']
        user_id = message['user_id']
        conversation_type = message['conversation_type']
        message_text = str(message['message_text']) if pd.notna(message['message_text']) else ""
        media_type = message['media_type'] if pd.notna(message['media_type']) else ""
        forwarded_count = message['forwarded_count']
        
        # Initialize result
        result = {
            'message_id': message_id,
            'action': 'digest',
            'message_type': 'unknown',
            'reason': 'Default classification',
            'confidence': 0.5,
            'evidence_message_ids': 'none'
        }
        
        # Priority 1: Security/Scam detection
        is_scam_msg, scam_reason = self.is_scam(message_text)
        if is_scam_msg:
            result['action'] = 'mute'
            result['message_type'] = 'scam'
            result['reason'] = scam_reason
            result['confidence'] = 0.85
            evidence = self.get_historical_evidence(user_id, message_text, conversation_type)
            result['evidence_message_ids'] = ';'.join(evidence) if evidence else 'none'
            return result
        
        # Priority 2: High forward count (likely spam)
        is_forward, forward_reason = self.is_forward_chain(forwarded_count)
        if is_forward:
            result['action'] = 'mute'
            result['message_type'] = 'forward'
            result['reason'] = forward_reason
            result['confidence'] = 0.83
            evidence = self.get_historical_evidence(user_id, message_text, conversation_type)
            result['evidence_message_ids'] = ';'.join(evidence) if evidence else 'none'
            return result
        
        # Check user's reaction to similar messages
        user_reactions = self.get_user_reaction_to_similar(user_id, message_text)
        
        # If user frequently dismisses/mutes similar content
        if user_reactions['dismissed'] >= 2 or user_reactions['muted'] >= 1:
            result['action'] = 'mute'
            result['message_type'] = 'promotion' if self.is_promotion(message_text)[0] else 'unknown'
            result['reason'] = 'User has dismissed or muted similar messages'
            result['confidence'] = 0.81
            evidence = self.get_historical_evidence(user_id, message_text, conversation_type)
            result['evidence_message_ids'] = ';'.join(evidence) if evidence else 'none'
            return result
        
        # Check if in quiet hours
        in_quiet_hours = self.is_in_quiet_hours(user_id, message['created_at'])
        
        # Context-specific routing
        if conversation_type == 'business':
            business_id = message['business_id']
            is_verified = self.is_business_verified(business_id)
            has_relationship = self.has_user_business_relationship(user_id, business_id)
            
            if is_verified and has_relationship:
                result['action'] = 'notify'
                result['message_type'] = 'business_update'
                result['reason'] = 'Verified business with user relationship'
                result['confidence'] = 0.89
            elif is_verified:
                result['action'] = 'digest'
                result['message_type'] = 'business_update'
                result['reason'] = 'Verified business but no recent relationship'
                result['confidence'] = 0.78
            else:
                result['action'] = 'mute'
                result['message_type'] = 'promotion'
                result['reason'] = 'Unverified business sender'
                result['confidence'] = 0.75
            
            evidence = self.get_historical_evidence(user_id, message_text, conversation_type)
            result['evidence_message_ids'] = ';'.join(evidence) if evidence else 'none'
            return result
        
        elif conversation_type == 'group':
            group_id = message['group_id']
            group_type, group_importance = self.get_group_importance(group_id, user_id)
            
            # Check for direct mention
            has_direct_mention = f"@{user_id}" in message_text
            
            # Check for urgent content
            is_urgent, urgent_reason = self.is_urgent_personal(message_text, has_direct_mention)
            
            if is_urgent and group_importance >= 0.6:
                result['action'] = 'notify'
                result['message_type'] = 'urgent'
                result['reason'] = urgent_reason + f" in {group_type} group"
                result['confidence'] = 0.87
            elif has_direct_mention:
                result['action'] = 'notify'
                result['message_type'] = 'personal'
                result['reason'] = 'Direct mention in group conversation'
                result['confidence'] = 0.87
            elif group_type in ['society', 'school_group'] and 'admin' in message_text.lower():
                result['action'] = 'notify'
                result['message_type'] = 'event'
                result['reason'] = 'Admin notice in important group'
                result['confidence'] = 0.87
            elif self.is_promotion(message_text)[0]:
                result['action'] = 'digest'
                result['message_type'] = 'promotion'
                result['reason'] = 'Promotional content in group'
                result['confidence'] = 0.84
            elif self.is_greeting(message_text)[0]:
                result['action'] = 'digest'
                result['message_type'] = 'greeting'
                result['reason'] = 'Greeting in group'
                result['confidence'] = 0.82
            else:
                result['action'] = 'digest'
                result['message_type'] = 'personal'
                result['reason'] = f'General message in {group_type} group'
                result['confidence'] = 0.8
            
            evidence = self.get_historical_evidence(user_id, message_text, conversation_type)
            result['evidence_message_ids'] = ';'.join(evidence) if evidence else 'none'
            return result
        
        elif conversation_type == 'personal':
            sender_id = message['sender_user_id']
            
            # Check for urgent content
            is_urgent, urgent_reason = self.is_urgent_personal(message_text, False)
            
            if is_urgent:
                result['action'] = 'notify'
                result['message_type'] = 'urgent'
                result['reason'] = urgent_reason + ' in personal message'
                result['confidence'] = 0.85
            elif self.is_greeting(message_text)[0]:
                result['action'] = 'digest'
                result['message_type'] = 'greeting'
                result['reason'] = 'Personal greeting'
                result['confidence'] = 0.8
            elif self.is_promotion(message_text)[0]:
                result['action'] = 'digest'
                result['message_type'] = 'promotion'
                result['reason'] = 'Promotional personal message'
                result['confidence'] = 0.78
            else:
                result['action'] = 'digest'
                result['message_type'] = 'personal'
                result['reason'] = 'General personal message'
                result['confidence'] = 0.82
            
            evidence = self.get_historical_evidence(user_id, message_text, conversation_type)
            result['evidence_message_ids'] = ';'.join(evidence) if evidence else 'none'
            return result
        
        # Handle media messages
        if media_type == 'image':
            result['action'] = 'digest'
            result['message_type'] = 'promotion'
            result['reason'] = 'Image message - default to digest'
            result['confidence'] = 0.84
            evidence = self.get_historical_evidence(user_id, message_text, conversation_type)
            result['evidence_message_ids'] = ';'.join(evidence) if evidence else 'none'
            return result
        
        elif media_type == 'voice':
            result['action'] = 'digest'
            result['message_type'] = 'personal'
            result['reason'] = 'Voice note - default to digest'
            result['confidence'] = 0.82
            evidence = self.get_historical_evidence(user_id, message_text, conversation_type)
            result['evidence_message_ids'] = ';'.join(evidence) if evidence else 'none'
            return result
        
        # Apply quiet hours reduction
        if in_quiet_hours and result['action'] == 'notify':
            # Downgrade to digest unless it's truly urgent
            if result['message_type'] not in ['urgent', 'scam']:
                result['action'] = 'digest'
                result['reason'] += ' (during quiet hours)'
                result['confidence'] *= 0.9
        
        evidence = self.get_historical_evidence(user_id, message_text, conversation_type)
        result['evidence_message_ids'] = ';'.join(evidence) if evidence else 'none'
        
        return result
    
    def process_all_messages(self) -> pd.DataFrame:
        """Process all messages and generate predictions"""
        results = []
        
        for idx, message in self.messages.iterrows():
            result = self.route_message(message)
            results.append(result)
        
        output_df = pd.DataFrame(results)
        output_df = output_df[['message_id', 'action', 'message_type', 'reason', 'confidence', 'evidence_message_ids']]
        
        return output_df

def main():
    # Set paths
    script_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_path = os.path.join(script_dir, '..', 'dataset')
    output_path = os.path.join(dataset_path, 'output.csv')
    
    # Initialize router
    router = MessageRouter(dataset_path)
    
    # Process all messages
    print("Processing messages...")
    output_df = router.process_all_messages()
    
    # Save results
    output_df.to_csv(output_path, index=False)
    print(f"Predictions saved to {output_path}")
    print(f"Total messages processed: {len(output_df)}")
    
    # Print summary
    print("\nAction distribution:")
    print(output_df['action'].value_counts())
    print("\nMessage type distribution:")
    print(output_df['message_type'].value_counts())

if __name__ == "__main__":
    main()