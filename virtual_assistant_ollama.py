# Virtual Assistant 3D with Ollama Integration
import sys
import time
import math
import requests
import json
import threading
from PyQt5.QtWidgets import (QApplication, QOpenGLWidget, QLabel, QVBoxLayout, QWidget, 
                             QTextEdit, QPushButton, QComboBox, QHBoxLayout, QScrollArea,
                             QLineEdit, QFrame, QSizePolicy)
from PyQt5.QtCore import QTimer, Qt, QPoint, pyqtSignal, QThread
from PyQt5.QtGui import QMouseEvent, QFont, QPainter, QPen, QBrush, QColor
from OpenGL.GL import *
from OpenGL.GLU import *

class OllamaAPI(QThread):
    """Thread for handling Ollama API calls"""
    response_received = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, model="llama3.2:latest"):
        super().__init__()
        self.model = model
        self.ollama_url = "http://localhost:11434/api/generate"
        
    def ask_question(self, question):
        """Send question to Ollama and get response"""
        try:
            payload = {
                "model": self.model,
                "prompt": question,
                "stream": False
            }
            
            print(f"Loading {self.model} (this may take a moment for first use)...")
            response = requests.post(self.ollama_url, json=payload, timeout=120)
            response.raise_for_status()
            
            result = response.json()
            answer = result.get('response', 'No response received')
            self.response_received.emit(answer)
            
        except requests.exceptions.Timeout:
            self.error_occurred.emit("Model loading timed out. Try again or use a smaller model.")
        except requests.exceptions.ConnectionError:
            self.error_occurred.emit("Cannot connect to Ollama. Make sure 'ollama serve' is running.")
        except requests.exceptions.RequestException as e:
            self.error_occurred.emit(f"Connection error: {str(e)}")
        except Exception as e:
            self.error_occurred.emit(f"Error: {str(e)}")

class SpeechBubble(QWidget):
    """Custom widget for speech bubbles"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # Text label
        self.text_label = QLabel("", self)
        self.text_label.setWordWrap(True)
        self.text_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.text_label.setStyleSheet("""
            QLabel {
                background-color: rgba(255, 255, 255, 0.95);
                border: 2px solid #4CAF50;
                border-radius: 15px;
                padding: 15px;
                font-size: 12px;
                font-family: Arial, sans-serif;
                color: #333;
                line-height: 1.4;
            }
        """)
        
        # Initial size
        self.setFixedSize(300, 150)
        self.text_label.setGeometry(10, 10, 280, 130)
        
        # Animation properties
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.update_animation)
        self.animation_timer.start(50)
        self.bubble_scale = 0.0
        self.target_scale = 0.0
        
        # Text animation properties
        self.text_animation_timer = QTimer()
        self.text_animation_timer.timeout.connect(self.update_text_animation)
        self.full_text = ""
        self.displayed_text = ""
        self.text_index = 0
        self.text_speed = 30  # milliseconds per character
        
    def show_text(self, text):
        """Show text in the speech bubble with animation"""
        self.full_text = text
        self.displayed_text = ""
        self.text_index = 0
        
        # Calculate optimal size based on text content
        self.resize_bubble_for_text(text)
        
        # Start text animation
        self.text_animation_timer.start(self.text_speed)
        
        self.target_scale = 1.0
        self.show()
        
    def update_text_animation(self):
        """Update text animation character by character"""
        if self.text_index < len(self.full_text):
            self.displayed_text += self.full_text[self.text_index]
            self.text_label.setText(self.displayed_text)
            self.text_index += 1
        else:
            # Animation complete
            self.text_animation_timer.stop()
        
    def resize_bubble_for_text(self, text):
        """Resize the bubble to fit the text content"""
        # Calculate text dimensions
        font = self.text_label.font()
        font_metrics = self.text_label.fontMetrics()
        
        # Set maximum width and calculate required height
        max_width = 600  # Increased maximum width
        min_width = 200  # Minimum width
        min_height = 100  # Minimum height
        
        # Calculate text width and height
        text_rect = font_metrics.boundingRect(0, 0, max_width, 0, Qt.TextWordWrap, text)
        
        # Calculate bubble dimensions
        bubble_width = max(min_width, min(max_width, text_rect.width() + 40))  # +40 for padding
        bubble_height = max(min_height, text_rect.height() + 40)  # +40 for padding
        
        # For very long text, use scrollable area
        if bubble_height > 400:
            bubble_height = 400  # Fixed height for scrollable content
            self.text_label.setWordWrap(True)
            self.text_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
            
            # Add scroll area for very long content
            if not hasattr(self, 'scroll_area'):
                self.scroll_area = QScrollArea(self)
                self.scroll_area.setWidget(self.text_label)
                self.scroll_area.setWidgetResizable(True)
                self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
                self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
                self.scroll_area.setStyleSheet("""
                    QScrollArea {
                        border: none;
                        background: transparent;
                    }
                    QScrollBar:vertical {
                        background: rgba(200, 200, 200, 0.3);
                        width: 8px;
                        border-radius: 4px;
                    }
                    QScrollBar::handle:vertical {
                        background: rgba(100, 100, 100, 0.5);
                        border-radius: 4px;
                        min-height: 20px;
                    }
                """)
            
            self.scroll_area.setGeometry(10, 10, bubble_width - 20, bubble_height - 20)
            self.scroll_area.show()
        else:
            # Normal text, no scroll needed
            if hasattr(self, 'scroll_area'):
                self.scroll_area.hide()
            self.text_label.setGeometry(10, 10, bubble_width - 20, bubble_height - 20)
        
        # Resize the bubble
        self.setFixedSize(bubble_width, bubble_height)
        
    def hide_bubble(self):
        """Hide the speech bubble with animation"""
        self.target_scale = 0.0
        
    def update_animation(self):
        """Update bubble animation"""
        if abs(self.bubble_scale - self.target_scale) > 0.01:
            self.bubble_scale += (self.target_scale - self.bubble_scale) * 0.2
            self.setWindowOpacity(self.bubble_scale)
            
            if self.bubble_scale < 0.01 and self.target_scale == 0.0:
                self.hide()

class ChatWindow(QWidget):
    """Simple floating chat input window"""
    message_sent = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_assistant = parent
        
        # Set window properties
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(400, 80)
        
        # Main layout
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        # Title bar
        title_label = QLabel("💬 Chat with Assistant")
        title_label.setStyleSheet("""
            QLabel {
                background-color: rgba(76, 175, 80, 0.9);
                color: white;
                padding: 6px;
                border-radius: 5px;
                font-size: 12px;
                font-weight: bold;
            }
        """)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # Input area
        input_layout = QHBoxLayout()
        
        # Text input
        self.text_input = QLineEdit()
        self.text_input.setPlaceholderText("Type your message here...")
        self.text_input.setStyleSheet("""
            QLineEdit {
                background-color: rgba(255, 255, 255, 0.95);
                border: 2px solid #4CAF50;
                border-radius: 20px;
                padding: 8px 15px;
                font-size: 12px;
                font-family: Arial, sans-serif;
            }
            QLineEdit:focus {
                border-color: #2E7D32;
            }
        """)
        self.text_input.returnPressed.connect(self.send_message)
        input_layout.addWidget(self.text_input)
        
        # Send button
        self.send_button = QPushButton("Send")
        self.send_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 20px;
                padding: 8px 20px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #2E7D32;
            }
        """)
        self.send_button.clicked.connect(self.send_message)
        input_layout.addWidget(self.send_button)
        
        layout.addLayout(input_layout)
        
        self.setLayout(layout)
        
        # Focus on input
        self.text_input.setFocus()
        
    def send_message(self):
        """Send the current message"""
        message = self.text_input.text().strip()
        if message:
            self.message_sent.emit(message)
            self.text_input.clear()
            self.text_input.setFocus()
            
    def keyPressEvent(self, event):
        """Handle keyboard shortcuts"""
        if event.key() == Qt.Key_Escape:
            self.hide()
        elif event.key() == Qt.Key_F1:
            self.text_input.setFocus()
        super().keyPressEvent(event)

class VirtualAssistantOllama(QOpenGLWidget):
    def __init__(self):
        super().__init__()
        
        # Set window properties for desktop overlay
        self.setWindowFlags(
            Qt.WindowStaysOnTopHint | 
            Qt.FramelessWindowHint | 
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setGeometry(300, 300, 400, 600)
        
        # Animation timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_animation)
        self.timer.start(16)  # ~60 FPS
        
        # Character properties
        self.rotation = 0
        self.idle_animation = 0
        self.breathing = 0
        self.arm_swing = 0
        self.leg_swing = 0
        
        # Mouse interaction
        self.mouse_pressed = False
        self.last_mouse_pos = QPoint()
        self.drag_offset = QPoint()
        
        # Character position and scale
        self.scale = 1.0
        self.position_x = 0
        self.position_y = 0
        self.position_z = -8
        
        # Animation states
        self.is_idle = True
        self.is_waving = False
        self.is_thinking = False
        self.wave_timer = 0
        self.thinking_timer = 0
        
        # Speech bubble
        self.speech_bubble = SpeechBubble()
        self.speech_bubble.hide()
        
        # Ollama integration
        self.ollama_api = OllamaAPI("llama3.2:latest")
        self.ollama_api.response_received.connect(self.on_response_received)
        self.ollama_api.error_occurred.connect(self.on_error_occurred)
        
        # Chat window
        self.chat_window = ChatWindow(self)
        self.chat_window.message_sent.connect(self.ask_question)
        self.chat_window.show()
        
        # Position chat window next to assistant
        self.position_chat_window()
        
    def initializeGL(self):
        # Initialize OpenGL context
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glClearColor(0.0, 0.0, 0.0, 0.0)  # Transparent background
        
        # Set up perspective projection
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(45, 1, 0.1, 100.0)
        glMatrixMode(GL_MODELVIEW)
        
    def paintGL(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        
        # Apply transformations
        glTranslatef(self.position_x, self.position_y, self.position_z)
        glRotatef(self.rotation, 0, 1, 0)
        glScalef(self.scale, self.scale, self.scale)
        
        # Draw the virtual assistant
        self.draw_human_figure()
        
    def draw_human_figure(self):
        """Draw a human-like figure with head, body, arms, and legs"""
        
        # Head
        glPushMatrix()
        glTranslatef(0, 2.5, 0)
        glScalef(0.8, 0.8, 0.8)
        
        # Change head color when thinking
        if self.is_thinking:
            glColor4f(1.0, 0.8, 0.8, 0.9)  # Slightly red when thinking
        else:
            glColor4f(1.0, 0.9, 0.8, 0.9)  # Normal skin color
        self.draw_sphere(0.6, 20, 20)
        
        # Eyes
        if self.is_thinking:
            glColor4f(1.0, 0.0, 0.0, 1.0)  # Red eyes when thinking
        else:
            glColor4f(0.0, 0.0, 0.0, 1.0)  # Black eyes
        glPushMatrix()
        glTranslatef(-0.2, 0.1, 0.5)
        self.draw_sphere(0.1, 10, 10)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(0.2, 0.1, 0.5)
        self.draw_sphere(0.1, 10, 10)
        glPopMatrix()
        
        # Smile or thinking expression
        glColor4f(0.0, 0.0, 0.0, 1.0)
        glPushMatrix()
        glTranslatef(0, -0.2, 0.5)
        if self.is_thinking:
            # Draw a thinking line
            glBegin(GL_LINES)
            glVertex3f(-0.1, 0, 0)
            glVertex3f(0.1, 0, 0)
            glEnd()
        else:
            # Draw a smile
            glRotatef(180, 1, 0, 0)
            self.draw_arc(0.3, 0.1, 20)
        glPopMatrix()
        glPopMatrix()
        
        # Torso
        glPushMatrix()
        glTranslatef(0, 1.0, 0)
        if self.is_thinking:
            glColor4f(0.1, 0.2, 0.6, 0.9)  # Darker blue when thinking
        else:
            glColor4f(0.2, 0.4, 0.8, 0.9)  # Normal blue shirt
        self.draw_cylinder(0.8, 1.5, 20)
        glPopMatrix()
        
        # Left Arm
        glPushMatrix()
        glTranslatef(-0.6, 1.5, 0)
        if self.is_thinking:
            glRotatef(45, 1, 0, 0)  # Arm on chin when thinking
        else:
            glRotatef(math.sin(self.arm_swing) * 20, 1, 0, 0)
        glColor4f(1.0, 0.9, 0.8, 0.9)  # Skin color
        self.draw_cylinder(0.15, 1.2, 10)
        
        # Left Hand
        glTranslatef(0, -0.6, 0)
        self.draw_sphere(0.2, 10, 10)
        glPopMatrix()
        
        # Right Arm
        glPushMatrix()
        glTranslatef(0.6, 1.5, 0)
        if self.is_waving:
            glRotatef(math.sin(self.wave_timer * 10) * 30, 1, 0, 0)
        elif self.is_thinking:
            glRotatef(45, 1, 0, 0)  # Arm on chin when thinking
        else:
            glRotatef(math.sin(self.arm_swing + 3.14) * 20, 1, 0, 0)
        glColor4f(1.0, 0.9, 0.8, 0.9)  # Skin color
        self.draw_cylinder(0.15, 1.2, 10)
        
        # Right Hand
        glTranslatef(0, -0.6, 0)
        self.draw_sphere(0.2, 10, 10)
        glPopMatrix()
        
        # Left Leg
        glPushMatrix()
        glTranslatef(-0.25, 0.2, 0)
        glRotatef(math.sin(self.leg_swing) * 10, 1, 0, 0)
        glColor4f(0.1, 0.1, 0.1, 0.9)  # Dark pants
        self.draw_cylinder(0.2, 1.0, 10)
        
        # Left Foot
        glTranslatef(0, -0.5, 0.1)
        glColor4f(0.3, 0.3, 0.3, 0.9)  # Dark shoes
        self.draw_sphere(0.25, 10, 10)
        glPopMatrix()
        
        # Right Leg
        glPushMatrix()
        glTranslatef(0.25, 0.2, 0)
        glRotatef(math.sin(self.leg_swing + 3.14) * 10, 1, 0, 0)
        glColor4f(0.1, 0.1, 0.1, 0.9)  # Dark pants
        self.draw_cylinder(0.2, 1.0, 10)
        
        # Right Foot
        glTranslatef(0, -0.5, 0.1)
        glColor4f(0.3, 0.3, 0.3, 0.9)  # Dark shoes
        self.draw_sphere(0.25, 10, 10)
        glPopMatrix()
        
    def draw_sphere(self, radius, slices, stacks):
        """Draw a sphere using quad strips"""
        for i in range(stacks):
            lat0 = math.pi * (-0.5 + i / stacks)
            z0 = math.sin(lat0)
            zr0 = math.cos(lat0)
            
            lat1 = math.pi * (-0.5 + (i + 1) / stacks)
            z1 = math.sin(lat1)
            zr1 = math.cos(lat1)
            
            glBegin(GL_QUAD_STRIP)
            for j in range(slices + 1):
                lng = 2 * math.pi * j / slices
                x = math.cos(lng)
                y = math.sin(lng)
                
                glNormal3f(x * zr0, y * zr0, z0)
                glVertex3f(x * zr0 * radius, y * zr0 * radius, z0 * radius)
                glNormal3f(x * zr1, y * zr1, z1)
                glVertex3f(x * zr1 * radius, y * zr1 * radius, z1 * radius)
            glEnd()
            
    def draw_cylinder(self, radius, height, slices):
        """Draw a cylinder"""
        glBegin(GL_QUAD_STRIP)
        for i in range(slices + 1):
            angle = 2 * math.pi * i / slices
            x = math.cos(angle) * radius
            z = math.sin(angle) * radius
            
            glNormal3f(x, 0, z)
            glVertex3f(x, height/2, z)
            glVertex3f(x, -height/2, z)
        glEnd()
        
        # Draw top and bottom caps
        glBegin(GL_TRIANGLE_FAN)
        glNormal3f(0, 1, 0)
        glVertex3f(0, height/2, 0)
        for i in range(slices + 1):
            angle = 2 * math.pi * i / slices
            x = math.cos(angle) * radius
            z = math.sin(angle) * radius
            glVertex3f(x, height/2, z)
        glEnd()
        
        glBegin(GL_TRIANGLE_FAN)
        glNormal3f(0, -1, 0)
        glVertex3f(0, -height/2, 0)
        for i in range(slices + 1):
            angle = 2 * math.pi * i / slices
            x = math.cos(angle) * radius
            z = math.sin(angle) * radius
            glVertex3f(x, -height/2, z)
        glEnd()
        
    def draw_arc(self, radius, thickness, segments):
        """Draw a simple arc for the smile"""
        glBegin(GL_QUAD_STRIP)
        for i in range(segments + 1):
            angle = math.pi * i / segments
            x1 = math.cos(angle) * radius
            y1 = math.sin(angle) * radius
            x2 = math.cos(angle) * (radius + thickness)
            y2 = math.sin(angle) * (radius + thickness)
            
            glVertex3f(x1, y1, 0)
            glVertex3f(x2, y2, 0)
        glEnd()
        
    def update_animation(self):
        """Update character animations"""
        # Idle breathing animation
        self.breathing = math.sin(time.time() * 2) * 0.05
        
        # Idle arm and leg movement
        self.arm_swing = time.time() * 1.5
        self.leg_swing = time.time() * 1.2
        
        # Wave animation
        if self.is_waving:
            self.wave_timer += 0.1
            if self.wave_timer > 2.0:  # Wave for 2 seconds
                self.is_waving = False
                self.wave_timer = 0
        
        # Thinking animation
        if self.is_thinking:
            self.thinking_timer += 0.1
            if self.thinking_timer > 3.0:  # Thinking for 3 seconds
                self.is_thinking = False
                self.thinking_timer = 0
        
        # Apply breathing to torso
        self.position_y += self.breathing * 0.1
        
        self.update()
        
                
    def ask_question(self, question):
        """Ask a question to the virtual assistant"""
        self.is_thinking = True
        self.thinking_timer = 0
        
        # Position speech bubble
        self.position_speech_bubble()
        
        # Start Ollama API call in thread
        self.ollama_api.ask_question(question)
        
    def on_response_received(self, response):
        """Handle response from Ollama"""
        self.is_thinking = False
        self.is_waving = True
        self.wave_timer = 0
        
        # Show response in speech bubble
        self.speech_bubble.show_text(response)
        
        # Auto-hide speech bubble after 10 seconds
        QTimer.singleShot(10000, self.speech_bubble.hide_bubble)
        
    def on_error_occurred(self, error):
        """Handle error from Ollama"""
        self.is_thinking = False
        error_msg = f"Sorry, I encountered an error: {error}"
        self.speech_bubble.show_text(error_msg)
        
        # Auto-hide speech bubble after 5 seconds
        QTimer.singleShot(5000, self.speech_bubble.hide_bubble)
        
    def position_speech_bubble(self):
        """Position speech bubble above the assistant"""
        assistant_pos = self.pos()
        bubble_x = assistant_pos.x() + 50
        bubble_y = assistant_pos.y() - 200
        self.speech_bubble.move(bubble_x, bubble_y)
        
    def position_chat_window(self):
        """Position chat window next to the assistant"""
        assistant_pos = self.pos()
        chat_x = assistant_pos.x() + self.width() + 20
        chat_y = assistant_pos.y()
        self.chat_window.move(chat_x, chat_y)
        
    def mousePressEvent(self, event):
        """Handle mouse press for dragging"""
        if event.button() == Qt.LeftButton:
            self.mouse_pressed = True
            self.last_mouse_pos = event.pos()
            self.drag_offset = event.pos() - self.pos()
            
            # Start waving animation when clicked
            self.is_waving = True
            self.wave_timer = 0
            
    def mouseMoveEvent(self, event):
        """Handle mouse movement for dragging"""
        if self.mouse_pressed:
            # Calculate new position
            new_pos = event.pos() - self.drag_offset
            
            # Keep within screen bounds
            screen_width = QApplication.desktop().width()
            screen_height = QApplication.desktop().height()
            
            new_x = max(0, min(screen_width - self.width(), new_pos.x()))
            new_y = max(0, min(screen_height - self.height(), new_pos.y()))
            
            self.move(new_x, new_y)
            self.position_speech_bubble()
            self.position_chat_window()
            
    def mouseReleaseEvent(self, event):
        """Handle mouse release"""
        self.mouse_pressed = False
        
    def wheelEvent(self, event):
        """Handle mouse wheel for scaling"""
        delta = event.angleDelta().y()
        if delta > 0:
            self.scale *= 1.1
        else:
            self.scale *= 0.9
        self.scale = max(0.3, min(2.0, self.scale))
        
    def keyPressEvent(self, event):
        """Handle keyboard input"""
        if event.key() == Qt.Key_R:
            # Reset position and scale
            self.scale = 1.0
            self.move(300, 300)
            self.position_speech_bubble()
            self.position_chat_window()
        elif event.key() == Qt.Key_W:
            # Wave animation
            self.is_waving = True
            self.wave_timer = 0
        elif event.key() == Qt.Key_Escape:
            self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Create the virtual assistant
    assistant = VirtualAssistantOllama()
    assistant.show()
    
    print("Virtual Assistant with Chat Window Started!")
    print("The assistant and chat window will appear on your desktop.")
    print("Use the chat window to interact with the assistant.")
    
    sys.exit(app.exec_())
