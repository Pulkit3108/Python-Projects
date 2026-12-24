from flask import Flask, render_template, request, redirect, abort
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


class ToDo(db.Model):
    sno = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    desc = db.Column(db.String(1000), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self) -> str:
        return(f"{self.sno}: {self.title}")


with app.app_context():
    db.create_all()


def fields():
    title = request.form.get("title", "").strip()
    desc = request.form.get("desc", "").strip()
    if not title or len(title) > 200 or len(desc) > 1000:
        abort(400, "Enter a title up to 200 characters and a description up to 1000.")
    return title, desc


@app.route('/', methods=['GET', 'POST'])
def create():
    if request.method == 'POST':
        title, desc = fields()
        todo = ToDo(title=title, desc=desc)
        db.session.add(todo)
        db.session.commit()
        return redirect('/')
    allToDo = ToDo.query.all()
    return(render_template('todo.html', allToDo=allToDo))


@app.route('/update/<int:sno>', methods=['GET', 'POST'])
def update(sno):
    if request.method == 'POST':
        title, desc = fields()
        todo = ToDo.query.get_or_404(sno)
        todo.title = title
        todo.desc = desc
        db.session.add(todo)
        db.session.commit()
        return(redirect('/'))
    todo = ToDo.query.get_or_404(sno)
    return(render_template('update.html', todo=todo))


@app.route('/delete/<int:sno>', methods=['POST'])
def delete(sno):
    todo = ToDo.query.get_or_404(sno)
    db.session.delete(todo)
    db.session.commit()
    return(redirect('/'))


if __name__ == "__main__":
    app.run()
