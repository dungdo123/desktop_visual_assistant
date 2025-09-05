# Virtual Assistant 3D - Desktop Floating Human-like Character
import sys
import time
import math
from PyQt5.QtWidgets import QApplication, QOpenGLWidget
from PyQt5.QtCore import QTimer, Qt, QPoint
from PyQt5.QtGui import QMouseEvent
from OpenGL.GL import *
from OpenGL.GLU import *

class VirtualAssistant3D(QOpenGLWidget):
    def __init__(self):
        super().__init__()
        
        # Set window properties for desktop overlay
        self.setWindowFlags(
            Qt.WindowStaysOnTopHint | 
            Qt.FramelessWindowHint | 
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setGeometry(300, 300, 400, 600)  # Taller for human figure
        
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
        self.wave_timer = 0
        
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
        glColor4f(1.0, 0.9, 0.8, 0.9)  # Skin color
        self.draw_sphere(0.6, 20, 20)
        
        # Eyes
        glColor4f(0.0, 0.0, 0.0, 1.0)  # Black eyes
        glPushMatrix()
        glTranslatef(-0.2, 0.1, 0.5)
        self.draw_sphere(0.1, 10, 10)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(0.2, 0.1, 0.5)
        self.draw_sphere(0.1, 10, 10)
        glPopMatrix()
        
        # Smile
        glColor4f(0.0, 0.0, 0.0, 1.0)
        glPushMatrix()
        glTranslatef(0, -0.2, 0.5)
        glRotatef(180, 1, 0, 0)
        self.draw_arc(0.3, 0.1, 20)
        glPopMatrix()
        glPopMatrix()
        
        # Torso
        glPushMatrix()
        glTranslatef(0, 1.0, 0)
        glColor4f(0.2, 0.4, 0.8, 0.9)  # Blue shirt
        self.draw_cylinder(0.8, 1.5, 20)
        glPopMatrix()
        
        # Left Arm
        glPushMatrix()
        glTranslatef(-0.6, 1.5, 0)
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
        
        # Apply breathing to torso
        self.position_y += self.breathing * 0.1
        
        self.update()
        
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
        elif event.key() == Qt.Key_W:
            # Wave animation
            self.is_waving = True
            self.wave_timer = 0
        elif event.key() == Qt.Key_Escape:
            self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Create the virtual assistant
    assistant = VirtualAssistant3D()
    assistant.show()
    
    print("Virtual Assistant 3D Started!")
    print("Controls:")
    print("- Click and drag to move the assistant around")
    print("- Mouse wheel to scale up/down")
    print("- R key to reset position and scale")
    print("- W key to make the assistant wave")
    print("- ESC to exit")
    
    sys.exit(app.exec_())
