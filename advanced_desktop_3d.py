# Advanced Desktop 3D Object with Movement and Interaction
import sys
import time
import math
from PyQt5.QtWidgets import QApplication, QMainWindow, QOpenGLWidget
from PyQt5.QtCore import QTimer, QPoint, Qt, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QMouseEvent, QKeyEvent
from PyQt5.QtOpenGL import QOpenGLShader, QOpenGLShaderProgram
import numpy as np

class AdvancedDesktop3D(QOpenGLWidget):
    def __init__(self):
        super().__init__()
        
        # Window properties for desktop overlay
        self.setWindowFlags(
            Qt.WindowStaysOnTopHint | 
            Qt.FramelessWindowHint | 
            Qt.Tool |
            Qt.WindowTransparentForInput  # Allows clicking through
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setGeometry(100, 100, 300, 300)
        
        # Animation and movement
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_animation)
        self.timer.start(16)  # 60 FPS
        
        # Object properties
        self.rotation_x = 0
        self.rotation_y = 0
        self.rotation_z = 0
        self.scale = 1.0
        self.position_x = 0
        self.position_y = 0
        self.position_z = -5
        
        # Movement parameters
        self.move_speed = 0.1
        self.rotate_speed = 2
        self.bounce_height = 0
        self.bounce_speed = 0.1
        
        # Mouse tracking for interaction
        self.last_mouse_pos = QPoint()
        self.mouse_pressed = False
        
    def initializeGL(self):
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glClearColor(0.0, 0.0, 0.0, 0.0)  # Transparent
        
        # Set up perspective projection
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(45, 1, 0.1, 100.0)
        glMatrixMode(GL_MODELVIEW)
        
    def paintGL(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        
        # Apply transformations
        glTranslatef(self.position_x, self.position_y + self.bounce_height, self.position_z)
        glRotatef(self.rotation_x, 1, 0, 0)
        glRotatef(self.rotation_y, 0, 1, 0)
        glRotatef(self.rotation_z, 0, 0, 1)
        glScalef(self.scale, self.scale, self.scale)
        
        # Draw multiple 3D objects
        self.draw_rotating_cube()
        self.draw_orbiting_spheres()
        
    def draw_rotating_cube(self):
        """Draw a rotating cube with gradient colors"""
        vertices = [
            # Front face
            [-1, -1,  1], [1, -1,  1], [1,  1,  1], [-1,  1,  1],
            # Back face
            [-1, -1, -1], [-1,  1, -1], [1,  1, -1], [1, -1, -1],
            # Top face
            [-1,  1, -1], [-1,  1,  1], [1,  1,  1], [1,  1, -1],
            # Bottom face
            [-1, -1, -1], [1, -1, -1], [1, -1,  1], [-1, -1,  1],
            # Right face
            [1, -1, -1], [1,  1, -1], [1,  1,  1], [1, -1,  1],
            # Left face
            [-1, -1, -1], [-1, -1,  1], [-1,  1,  1], [-1,  1, -1]
        ]
        
        colors = [
            [1.0, 0.0, 0.0],  # Red
            [0.0, 1.0, 0.0],  # Green
            [0.0, 0.0, 1.0],  # Blue
            [1.0, 1.0, 0.0],  # Yellow
            [1.0, 0.0, 1.0],  # Magenta
            [0.0, 1.0, 1.0]   # Cyan
        ]
        
        glBegin(GL_QUADS)
        for i, face in enumerate(vertices):
            glColor3fv(colors[i // 4])
            for vertex in face:
                glVertex3fv(vertex)
        glEnd()
        
    def draw_orbiting_spheres(self):
        """Draw small spheres orbiting around the main object"""
        time_factor = time.time() * 2
        
        for i in range(3):
            angle = time_factor + i * 2.09  # 120 degrees apart
            radius = 3.0
            x = math.cos(angle) * radius
            y = math.sin(angle) * radius
            z = math.sin(time_factor + i) * 0.5
            
            glPushMatrix()
            glTranslatef(x, y, z)
            glColor3f(0.8, 0.8, 1.0)
            self.draw_sphere(0.3, 10, 10)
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
            
    def update_animation(self):
        """Update object animation"""
        # Continuous rotation
        self.rotation_x += self.rotate_speed
        self.rotation_y += self.rotate_speed * 0.7
        self.rotation_z += self.rotate_speed * 0.3
        
        # Bouncing effect
        self.bounce_height = math.sin(time.time() * 3) * 0.5
        
        # Auto-movement (optional)
        self.position_x += math.sin(time.time() * 0.5) * 0.01
        self.position_y += math.cos(time.time() * 0.3) * 0.01
        
        # Scale pulsing
        self.scale = 1.0 + math.sin(time.time() * 2) * 0.1
        
        self.update()
        
    def mousePressEvent(self, event):
        """Handle mouse press for interaction"""
        if event.button() == Qt.LeftButton:
            self.mouse_pressed = True
            self.last_mouse_pos = event.pos()
            
    def mouseMoveEvent(self, event):
        """Handle mouse movement for rotation control"""
        if self.mouse_pressed:
            dx = event.x() - self.last_mouse_pos.x()
            dy = event.y() - self.last_mouse_pos.y()
            
            self.rotation_y += dx * 0.5
            self.rotation_x += dy * 0.5
            
            self.last_mouse_pos = event.pos()
            
    def mouseReleaseEvent(self, event):
        """Handle mouse release"""
        self.mouse_pressed = False
        
    def wheelEvent(self, event):
        """Handle mouse wheel for zooming"""
        delta = event.angleDelta().y()
        if delta > 0:
            self.scale *= 1.1
        else:
            self.scale *= 0.9
        self.scale = max(0.1, min(3.0, self.scale))
        
    def keyPressEvent(self, event):
        """Handle keyboard input for movement"""
        if event.key() == Qt.Key_W:
            self.position_z += self.move_speed
        elif event.key() == Qt.Key_S:
            self.position_z -= self.move_speed
        elif event.key() == Qt.Key_A:
            self.position_x -= self.move_speed
        elif event.key() == Qt.Key_D:
            self.position_x += self.move_speed
        elif event.key() == Qt.Key_Q:
            self.position_y += self.move_speed
        elif event.key() == Qt.Key_E:
            self.position_y -= self.move_speed
        elif event.key() == Qt.Key_Escape:
            self.close()

# Desktop movement controller
class Desktop3DController:
    def __init__(self, widget):
        self.widget = widget
        self.move_timer = QTimer()
        self.move_timer.timeout.connect(self.move_around_desktop)
        self.move_timer.start(100)  # Update every 100ms
        
        self.direction = 1
        self.speed = 2
        
    def move_around_desktop(self):
        """Move the 3D object around the desktop"""
        current_pos = self.widget.pos()
        screen_width = QApplication.desktop().width()
        screen_height = QApplication.desktop().height()
        
        # Bounce around screen edges
        new_x = current_pos.x() + self.speed * self.direction
        new_y = current_pos.y() + self.speed * 0.5
        
        if new_x <= 0 or new_x >= screen_width - self.widget.width():
            self.direction *= -1
            new_x = max(0, min(screen_width - self.widget.width(), new_x))
            
        if new_y <= 0 or new_y >= screen_height - self.widget.height():
            new_y = max(0, min(screen_height - self.widget.height(), new_y))
            
        self.widget.move(int(new_x), int(new_y))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Create the 3D widget
    widget = AdvancedDesktop3D()
    widget.show()
    
    # Optional: Add desktop movement controller
    controller = Desktop3DController(widget)
    
    sys.exit(app.exec_())
