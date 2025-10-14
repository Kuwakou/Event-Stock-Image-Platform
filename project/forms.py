from flask_wtf import FlaskForm
from wtforms.fields import SubmitField, StringField, PasswordField, SelectField
from wtforms.fields import TextAreaField, RadioField, DecimalField, IntegerField, FloatField
from wtforms.fields import DateTimeLocalField
from flask_wtf.file import FileField, FileAllowed
from wtforms.validators import InputRequired, email


class LoginForm(FlaskForm):
    """Form for user login."""
    username = StringField("Username", validators=[InputRequired()])
    password = PasswordField("Password", validators=[InputRequired()])
    submit = SubmitField("Login")


class RegisterForm(FlaskForm):
    """Form for user registry."""
    username = StringField("Username", validators=[InputRequired()])
    password = PasswordField("Password", validators=[InputRequired()])
    email = StringField("Email", validators=[InputRequired(), email()])
    firstname = StringField("Your first name", validators=[InputRequired()])
    surname = StringField("Your surname", validators=[InputRequired()])
    role = SelectField("Role", choices=[
                       ('customer', 'Customer'), ('vendor', 'Vendor')], validators=[InputRequired()])
    submit = SubmitField("Make Account")


class AddItemForm(FlaskForm):
    """Form for adding an item."""
    item_title = StringField("Photo Name", validators=[InputRequired()])
    item_description = TextAreaField(
        "Description", validators=[InputRequired()])
    item_stock = IntegerField("Stock", validators=[InputRequired()])
    item_price = DecimalField("Price", validators=[InputRequired()])
    item_image = FileField('Product Image', validators=[
        FileAllowed(['jpg', 'jpeg', 'png'], 'Only image files are allowed!')
    ])
    item_tags = StringField('Tags (comma separated)',
                            validators=[InputRequired()])
    item_location = StringField('Location', validators=[InputRequired()])
    item_camera = StringField('Camera Model', validators=[InputRequired()])
    item_license = StringField('License', validators=[InputRequired()])
    tour_submit = SubmitField("Add Item")
