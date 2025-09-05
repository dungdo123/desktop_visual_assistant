# Simple Desktop 3D Object - Fixed Version
import sys
import time
import math
from PyQt5.QtWidgets import QApplication, QOpenGLWidget
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtOpenGL import QOpenGLContext
from OpenGL.GL import *
from OpenGL.GLU import *

class SimpleDesktop3D(QOpenGLWidget):
    def __init__(self):
        super().__init__()
        
        # Set window properties for desktop overlay
        self.setWindowFlags(
            Qt.WindowStaysOnTopHint | 
            Qt.FramelessWindowHint | 
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setGeometry(100, 100, 300, 300)
        
        # Animation timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update)
        self.timer.start(16)  # ~60 FPS
        
        self.rotation = 0
        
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
        
        # Move the object back so we can see it
        glTranslatef(0, 0, -5)
        
        # Rotate the cube
        glRotatef(self.rotation, 1, 1, 0)
        self.rotation += 1
        
        # Draw a rotating cube
        self.draw_cube()
        
        # Draw orbiting spheres
        self.draw_orbiting_spheres()
        
    def draw_cube(self):
        """Draw a colorful rotating cube"""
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
            [1.0, 0.0, 0.0, 0.8],  # Red
            [0.0, 1.0, 0.0, 0.8],  # Green
            [0.0, 0.0, 1.0, 0.8],  # Blue
            [1.0, 1.0, 0.0, 0.8],  # Yellow
            [1.0, 0.0, 1.0, 0.8],  # Magenta
            [0.0, 1.0, 1.0, 0.8]   # Cyan
        ]
        
        glBegin(GL_QUADS)
        for i, face in enumerate(vertices):
            glColor4fv(colors[i // 4])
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
            glColor4f(0.8, 0.8, 1.0, 0.6)  # Semi-transparent blue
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
    widget = SimpleDesktop3D()
    widget.show()
    
    # Optional: Add desktop movement controller
    # controller = Desktop3DController(widget)
    
    print("Desktop 3D Object Started!")
    print("The 3D object should appear on your desktop.")
    print("Close the window to exit.")
    
    sys.exit(app.exec_())
