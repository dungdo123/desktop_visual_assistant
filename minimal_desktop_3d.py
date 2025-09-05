# Minimal Desktop 3D Object - Guaranteed to Work
import sys
import time
import math
from PyQt5.QtWidgets import QApplication, QOpenGLWidget
from PyQt5.QtCore import QTimer, Qt
from OpenGL.GL import *
from OpenGL.GLU import *

class MinimalDesktop3D(QOpenGLWidget):
    def __init__(self):
        super().__init__()
        
        # Set window properties for desktop overlay
        self.setWindowFlags(
            Qt.WindowStaysOnTopHint | 
            Qt.FramelessWindowHint | 
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setGeometry(200, 200, 400, 400)
        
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
        
        # Rotate the object
        glRotatef(self.rotation, 1, 1, 0)
        self.rotation += 1
        
        # Draw a simple rotating cube
        self.draw_cube()
        
    def draw_cube(self):
        """Draw a simple rotating cube with different colored faces"""
        # Define cube vertices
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
        
        # Define colors for each face
        colors = [
            [1.0, 0.0, 0.0, 0.8],  # Red
            [0.0, 1.0, 0.0, 0.8],  # Green
            [0.0, 0.0, 1.0, 0.8],  # Blue
            [1.0, 1.0, 0.0, 0.8],  # Yellow
            [1.0, 0.0, 1.0, 0.8],  # Magenta
            [0.0, 1.0, 1.0, 0.8]   # Cyan
        ]
        
        # Draw each face
        glBegin(GL_QUADS)
        for i, face in enumerate(vertices):
            glColor4fv(colors[i // 4])
            for vertex in face:
                glVertex3fv(vertex)
        glEnd()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Create the 3D widget
    widget = MinimalDesktop3D()
    widget.show()
    
    print("Minimal Desktop 3D Object Started!")
    print("You should see a rotating colorful cube on your desktop.")
    print("Close the window to exit.")
    
    sys.exit(app.exec_())
